"""FR-8: semantically-fit Pexels footage with 30-day dedup + staple suppression.

Pipeline (spec §6 D, no few-shot):
1. **Terms** — LLM derives 3-6 short English stock-footage search phrases from
   the Farsi script/idea card via ``supervisor/llm.py``.
2. **Search** — each phrase goes through MPT's stock video search for the
   configured source (``[supervisor] clip_source``: pexels default / pixabay /
   coverr — config-only switch, FR-14-style; portrait 9:16, min clip 5s).
3. **Filter** — drop asset ids in the last 30 days of ``clip_usage.json`` and
   suppress staples (``downloads >= cfg.clip_max_downloads``); unknown
   download counts never suppress.
4. **Rank** — LLM ranks the surviving candidates against the phrases (JSON
   array of asset ids, best first). When the ranking LLM fails, the
   keyword-match (search) order is kept instead — the 30-day dedup is
   enforced in both paths.
5. **Download** — selected clips are downloaded into MPT's local-materials
   dir (``storage/local_videos/``, the dir ``preprocess_video`` whitelists) and
   the used asset ids are logged in ``clip_usage.json``.

The selection is returned as a ``ClipSelection`` whose ``apply_to_params``
sets ``params.video_source="local"`` + ``params.video_materials`` for the
FR-9 build stage.

Live P-1b note: the Pexels per-video download-stat field name
(``download_count``, captured in ``app/services/material.py``) and live
behavior are verified against the operator's ``pexels_api_keys`` once
configured; until then unknown download counts simply never trigger staple
suppression.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Callable, Optional

from loguru import logger

from supervisor.store import ClipUsageStore, DailyRun, DailyRunStore, IdeaCardStore

MIN_CLIP_DURATION = 5
DEFAULT_CLIP_COUNT = 18  # ~60-90s of reel at MPT's default 5s clip duration
# Pool-size guard: when the *primary* scene terms leave fewer than this many
# distinct candidates, the reel is starved of footage and we top up with a
# broad concrete search set. Set to 3 so a normal search result (4-6 clips
# per term) is left untouched — the guard only fires when the scene genuinely
# under-matched the catalog (e.g. an abstract term that returns 0-2).
MIN_POOL_SIZE = 3

# Concrete, source-friendly single-subject phrases used to top up a thin pool.
# Kept deliberately broad (people / places / hands / objects) so they match
# nearly any reel scene. Only searched when the LLM terms leave a pool smaller
# than MIN_POOL_SIZE; never a substitute for a good term set.
FALLBACK_SEARCH_TERMS = [
    "person smiling",
    "city street",
    "group of friends",
    "hands typing",
    "person walking",
    "office worker",
    "person thinking",
    "nature landscape",
]

# Spec §6 D prompt contracts. The term prompt is tuned for stock-footage
# keyword matching: concrete, single-subject, visually filmable phrases that
# return real results. Abstract or compound terms (e.g. "social anxiety",
# "crowd of people") return 0-1 clips on Pixabay; simple concrete subjects
# ("person smiling", "city street", "group of friends") return 2-6.
TERM_SYSTEM = (
    "List 6-8 short English stock-footage search phrases that match this scene.\n"
    "Rules:\n"
    "- Each phrase must be a CONCRETE, visually filmable subject: a person doing "
    "something, an object, a place, or a crowd. Examples: 'person smiling', "
    "'city street', 'hands typing', 'group of friends', 'office worker'.\n"
    "- NEVER use abstract or emotional-only words alone ('anxiety', 'success', "
    "'freedom', 'stress'). Instead name the concrete visual that expresses it "
    "(for social anxiety: 'person avoiding eye contact', 'crowd of people').\n"
    "- Prefer simple singular nouns over multi-word compounds; 'crowd' matches "
    "better than 'crowd of people'.\n"
    "- Give enough distinct concrete angles to cover the scene, because stock "
    "engines return few results per term; more distinct terms = better coverage.\n"
    "JSON array of strings only."
)
RANK_SYSTEM = (
    "Rank these stock clips against the scene terms. Reply with a JSON array of "
    "up to {limit} asset ids, best first. No other text."
)


class ClipRankError(RuntimeError):
    """FR-8 could not deliver semantically-fit, deduplicated footage."""


# ---------------------------------------------------------------------------
# LLM JSON plumbing (terms + ranking both return raw JSON arrays)
# ---------------------------------------------------------------------------

def parse_json_array(text: str) -> list:
    """Extract the first JSON array from a raw LLM response.

    Tolerates code fences and surrounding prose: the first ``[`` ... matching
    ``]`` block is parsed. Returns ``[]`` when no parseable array exists.
    """
    if not text or not text.strip():
        return []
    start = text.find("[")
    if start == -1:
        return []
    depth = 0
    in_string = False
    escaped = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                try:
                    parsed = json.loads(text[start : i + 1])
                except ValueError:
                    return []
                return parsed if isinstance(parsed, list) else []
    return []


def _clean_terms(rows: list, cap: int) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for row in rows:
        if not isinstance(row, str):
            continue
        term = row.strip()
        if not term or term in seen:
            continue
        seen.add(term)
        out.append(term)
        if len(out) == cap:
            break
    return out


# ---------------------------------------------------------------------------
# Steps 1 + 4: LLM term derivation + candidate ranking
# ---------------------------------------------------------------------------

def derive_scene_terms(
    script_farsi: str,
    card_text: str,
    llm_fn: Optional[Callable[[str, str], str]] = None,
    max_terms: int = 6,
) -> list[str]:
    """LLM step 1: 3-6 English stock-footage phrases for the scene."""
    llm = llm_fn or _default_llm()
    user = f"Scene (idea card):\n{card_text}\n\nNarration (Farsi):\n{script_farsi}"
    rows = parse_json_array(llm(TERM_SYSTEM, user))
    terms = _clean_terms(rows, max_terms)
    if not terms:
        raise ClipRankError(
            "LLM term derivation returned no usable phrases (JSON array of strings expected)"
        )
    return terms


def rank_clips(
    candidates: list[dict],
    terms: list[str],
    llm_fn: Optional[Callable[[str, str], str]],
    limit: int,
) -> list[str]:
    """LLM step 4: rank surviving candidates; returns ordered asset ids
    (only ids present in ``candidates``, deduped, capped at ``limit``)."""
    rows = [
        {
            "asset_id": c["asset_id"],
            "title": c.get("title", ""),
            "description": c.get("description", ""),
            "duration": c.get("duration"),
            "downloads": c.get("downloads"),
        }
        for c in candidates
    ]
    user = (
        f"Terms: {terms}\n\nClips:\n{json.dumps(rows, ensure_ascii=False)}"
    )
    known = {c["asset_id"] for c in candidates}
    raw = parse_json_array(llm_fn(RANK_SYSTEM.format(limit=limit), user))
    seen: set[str] = set()
    valid: list[str] = []
    for row in raw:
        # Pexels/Pixabay asset ids are ints; the LLM may return them as numbers,
        # strings, or wrapped in {"asset_id": ...} objects. Accept all three
        # forms so a well-formed ranking that just wraps ids is not silently
        # dropped (which would force the keyword-match fallback).
        if isinstance(row, dict):
            asset_id = row.get("asset_id")
            if asset_id is None:
                continue
        elif isinstance(row, bool):
            continue
        else:
            asset_id = row
        asset_id = str(asset_id).strip()
        if not asset_id or asset_id in seen:
            continue
        if asset_id in known:
            seen.add(asset_id)
            valid.append(asset_id)
        if len(valid) == limit:
            break
    if not valid:
        raise ClipRankError(
            "LLM clip ranking returned no usable asset ids "
            "(JSON array of ids, or of {\"asset_id\": ...} objects, expected)"
        )
    return valid


def _default_llm() -> Callable[[str, str], str]:
    from supervisor.llm import complete  # noqa: PLC0415 - keep MPT imports lazy

    return complete


# ---------------------------------------------------------------------------
# Steps 2-3 + 5: search, dedup/staple filter, local download
# ---------------------------------------------------------------------------

def candidates_from_materials(materials: list) -> list[dict]:
    """Dedupe MPT ``MaterialInfo`` candidates by Pexels asset id (first wins),
    keeping the original object for the download step."""
    by_id: dict[str, dict] = {}
    for material in materials or []:
        source = material.source_info if isinstance(material.source_info, dict) else {}
        asset_id = source.get("asset_id")
        if asset_id in (None, ""):
            continue
        asset_id = str(asset_id)
        if asset_id in by_id:
            continue
        by_id[asset_id] = {
            "asset_id": asset_id,
            "title": str(source.get("title") or ""),
            "description": str(source.get("description") or ""),
            "duration": material.duration,
            "downloads": source.get("downloads"),
            "material": material,
        }
    return list(by_id.values())


def recently_used_ids(clip_store: ClipUsageStore, date_tehran: str, days: int = 30) -> set[str]:
    """Asset ids used within the 30 days BEFORE ``date_tehran`` (the FR-8
    dedup window; deterministic for resumed runs, unlike ``date.today()``)."""
    cutoff = (date.fromisoformat(date_tehran) - timedelta(days=days)).isoformat()
    return {
        str(r.get("pexels_asset_id"))
        for r in clip_store.load()
        if str(r.get("used_date", "")) >= cutoff
    }


def filter_candidates(
    candidates: list[dict],
    clip_store: ClipUsageStore,
    date_tehran: str,
    clip_max_downloads: int,
) -> list[dict]:
    """The 30-day dedup + staple suppression: drops recently-used asset ids
    and clips whose known download count reaches ``clip_max_downloads``.
    Unknown counts (``downloads is None``) never suppress."""
    used = recently_used_ids(clip_store, date_tehran)
    kept = []
    for candidate in candidates:
        if candidate["asset_id"] in used:
            continue
        downloads = candidate.get("downloads")
        if isinstance(downloads, (int, float)) and not isinstance(downloads, bool):
            if downloads >= clip_max_downloads:
                continue
        kept.append(candidate)
    return kept


def default_search(
    search_term: str,
    minimum_duration: int = MIN_CLIP_DURATION,
    clip_source: str = "pexels",
):
    """MPT's stock video search for the configured source (FR-8 ``clip_source``).

    Any provider with MPT's ``search_videos_<source>`` function works
    (pexels / pixabay / coverr); the switch is config-only, FR-14-style.
    """
    from app.services.material import (  # noqa: PLC0415 - keep MPT imports lazy
        search_videos_coverr,
        search_videos_pexels,
        search_videos_pixabay,
    )

    searches = {
        "pexels": search_videos_pexels,
        "pixabay": search_videos_pixabay,
        "coverr": search_videos_coverr,
    }
    search = searches.get(clip_source)
    if search is None:
        raise ClipRankError(
            f"unknown clip_source {clip_source!r} (expected one of {sorted(searches)})"
        )
    return search(search_term, minimum_duration, "9:16")


def default_download(material, local_dir: Optional[str] = None) -> str:
    """MPT's ``save_video`` into the local-materials dir (cached by URL hash,
    atomic publish, media-validated)."""
    from app.services.material import save_video  # noqa: PLC0415
    from app.utils import utils  # noqa: PLC0415

    save_dir = local_dir or utils.storage_dir("local_videos", create=True)
    return save_video(material.url, save_dir=save_dir)


def default_material_factory(**kwargs):
    """MPT's ``MaterialInfo`` (the FR-9 build consumes these objects)."""
    from app.models.schema import MaterialInfo  # noqa: PLC0415

    return MaterialInfo(**kwargs)


# ---------------------------------------------------------------------------
# Orchestrator + result
# ---------------------------------------------------------------------------

@dataclass
class ClipSelection:
    """The day's clip decision for the FR-9 build stage."""

    terms: list[str]
    ranked: bool                    # True = LLM-ranked order; False = keyword-match fallback
    materials: list = field(default_factory=list)      # MPT MaterialInfo objects
    asset_ids: list[str] = field(default_factory=list)
    local_paths: list[str] = field(default_factory=list)

    def apply_to_params(self, params) -> None:
        """Set the three video-build fields (FR-8 card): local source + the
        downloaded materials + the search terms for the record."""
        params.video_source = "local"
        params.video_materials = list(self.materials)
        params.video_terms = " ".join(self.terms)


def select_clips(
    cfg,
    date_tehran: str,
    run_id: str,
    clip_store: ClipUsageStore,
    *,
    script_farsi: str = "",
    card_text: str = "",
    fallback_terms: Optional[list[str]] = None,
    llm_fn: Optional[Callable[[str, str], str]] = None,
    search_fn: Optional[Callable[[str], list]] = None,
    download_fn: Optional[Callable] = None,
    material_factory: Optional[Callable] = None,
    clip_count: int = DEFAULT_CLIP_COUNT,
    top_up_min: int = MIN_POOL_SIZE,
) -> ClipSelection:
    """FR-8 entry point: terms -> search -> dedup/staple filter -> LLM rank
    (keyword-match fallback) -> local download -> clip_usage.json log.

    ``top_up_min`` sets the pool-size floor for the thin-pool top-up guard:
    when the primary scene terms leave fewer than ``top_up_min`` distinct
    candidates, the broad concrete ``FALLBACK_SEARCH_TERMS`` set is searched
    (incrementally, up to the floor) so the reel is not starved of footage.
    ``make_clips_stage`` always passes the default floor; tests that mock the
    search to return a fixed small pool can pass ``top_up_min=0`` to keep the
    top-up from firing.
    """
    search = search_fn or (
        lambda term: default_search(
            term, MIN_CLIP_DURATION, getattr(cfg, "clip_source", "pexels")
        )
    )
    download = download_fn or default_download
    factory = material_factory or default_material_factory
    llm = llm_fn or _default_llm()

    # Step 1: LLM terms; on failure fall back to the keyword-match terms.
    ranked = True
    try:
        terms = derive_scene_terms(script_farsi, card_text, llm_fn=llm)
    except ClipRankError:
        ranked = False
        terms = _clean_terms(fallback_terms or [], 6)
        if not terms:
            raise ClipRankError(
                "no scene terms: LLM derivation failed and no fallback terms were provided"
            )
        logger.warning("FR-8: LLM term derivation failed; keyword-match fallback terms: {}", terms)

    # Step 2: search every phrase (a failing phrase never blocks the others).
    materials: list = []
    for term in terms:
        try:
            found = search(term)
        except Exception as exc:  # noqa: BLE001 - surface as a day-level failure
            raise ClipRankError(f"pexels video search failed for term {term!r}: {exc}") from exc
        materials.extend(found or [])

    # Step 2b: pool-size guard. If the scene terms leave too few distinct
    # candidates, the reel is starved of footage. Top up with a broad concrete
    # search set, incrementally, stopping as soon as the candidate pool
    # reaches the floor. The LLM terms stay authoritative for ordering; the
    # top-up only widens the candidate pool.
    primary_pool = candidates_from_materials(materials)
    if top_up_min and len(primary_pool) < top_up_min:
        top_up = [t for t in FALLBACK_SEARCH_TERMS if t not in terms]
        extra: list = []
        for term in top_up:
            if len(candidates_from_materials(list(materials) + extra)) >= top_up_min:
                break
            try:
                found = search(term) or []
            except Exception as exc:  # noqa: BLE001 - a failing top-up never blocks
                logger.warning("FR-8: top-up search failed for term {}: {}", term, exc)
                continue
            extra.extend(found)
        if extra:
            logger.info(
                "FR-8: thin pool ({}) below floor ({}); topped up with {} term(s)",
                len(primary_pool), top_up_min, len(extra),
            )
            materials = list(materials) + extra

    # Step 3: 30-day dedup + staple suppression (enforced in every path).
    candidates = filter_candidates(
        candidates_from_materials(materials),
        clip_store,
        date_tehran,
        int(getattr(cfg, "clip_max_downloads", 10000)),
    )
    if not candidates:
        raise ClipRankError(
            f"no Pexels candidates for {len(terms)} term(s): every clip is "
            "deduplicated (30-day clip_usage) or a high-download staple"
        )

    # Step 4: LLM rank; keyword-match (search) order when the ranking fails.
    if ranked:
        try:
            ordered_ids = rank_clips(candidates, terms, llm, clip_count)
        except ClipRankError:
            ranked = False
            ordered_ids = [c["asset_id"] for c in candidates][:clip_count]
            logger.warning("FR-8: LLM clip ranking failed; keyword-match order kept (dedup still enforced)")
    else:
        ordered_ids = [c["asset_id"] for c in candidates][:clip_count]
    by_id = {c["asset_id"]: c for c in candidates}
    selected = [by_id[asset_id] for asset_id in ordered_ids]

    # Step 5: download into the local-materials dir. Best-effort like MPT's own
    # download_videos (failed clips are backfilled by later candidates); a
    # failure only escalates to a day-level error when NOTHING downloaded.
    chosen_materials: list = []
    local_paths: list[str] = []
    logged_ids: list[str] = []
    failures: list[str] = []
    for candidate in selected:
        material = candidate["material"]
        try:
            local_path = download(material)
        except Exception as exc:  # noqa: BLE001
            failures.append(f"asset {candidate['asset_id']}: {exc}")
            logger.warning("FR-8: clip download failed, continuing: asset {} -> {}",
                           candidate["asset_id"], exc)
            continue
        if not local_path:
            failures.append(f"asset {candidate['asset_id']}: no file returned")
            continue
        source = material.source_info if isinstance(material.source_info, dict) else {}
        chosen_materials.append(
            factory(
                provider=getattr(material, "provider", "pexels"),
                url=local_path,
                duration=material.duration,
                source_info={
                    "asset_id": candidate["asset_id"],
                    "downloads": candidate.get("downloads"),
                    "search_term": source.get("search_term"),
                    "source_page": source.get("source_page"),
                    "creator": source.get("creator"),
                    "rendition": source.get("rendition"),
                },
            )
        )
        local_paths.append(local_path)
        logged_ids.append(candidate["asset_id"])

    if not chosen_materials:
        raise ClipRankError(
            "no clips could be downloaded for run "
            f"{run_id} ({len(selected)} candidate(s)): {'; '.join(failures)}"
        )
    if failures:
        logger.warning(
            "FR-8: run {} kept {}/{} clip(s); failed: {}",
            run_id, len(chosen_materials), len(selected), failures,
        )

    for asset_id in logged_ids:
        clip_store.add(asset_id, date_tehran, run_id)

    logger.info(
        "FR-8: run {} kept {} clip(s) for {} (ranked={}) terms {}",
        run_id, len(chosen_materials), date_tehran, "llm" if ranked else "keyword", terms,
    )
    return ClipSelection(
        terms=terms,
        ranked=ranked,
        materials=chosen_materials,
        asset_ids=list(logged_ids),
        local_paths=local_paths,
    )


# ---------------------------------------------------------------------------
# FR-13 stage seam
# ---------------------------------------------------------------------------

def make_clips_stage(
    cfg,
    *,
    store: Optional[DailyRunStore] = None,
    clip_store: Optional[ClipUsageStore] = None,
    idea_store: Optional[IdeaCardStore] = None,
    search_fn: Optional[Callable[[str], list]] = None,
    download_fn: Optional[Callable] = None,
    llm_fn: Optional[Callable[[str, str], str]] = None,
    material_factory: Optional[Callable] = None,
    clip_count: int = DEFAULT_CLIP_COUNT,
    top_up_min: int = MIN_POOL_SIZE,
) -> "Stage":
    """FR-8 stage: the day's clip selection inside the FR-13 engine.

    Idempotent per Tehran date: a run whose ``clip_materials`` are already on
    disk is not re-selected (no duplicate Pexels fetches on a same-day
    resume). The decision is recorded on the run (``clip_terms`` /
    ``clip_materials``) for the FR-9 build stage to apply via
    ``ClipSelection.apply_to_params``."""
    from supervisor.flow import Stage  # noqa: PLC0415 - lazy: flow imports this module's siblings lazily

    def run_stage(run: DailyRun) -> None:
        active_store = store or DailyRunStore()
        active_clip_store = clip_store or ClipUsageStore()

        if run.clip_materials and all(
            m.get("url") and os.path.exists(m["url"]) for m in run.clip_materials
        ):
            logger.info("FR-8: run {} reusing already-selected clips", run.run_id)
            return

        card_text = ""
        fallback_terms: list[str] = []
        active_idea_store = idea_store or IdeaCardStore()
        if run.picked_card_id:
            card = active_idea_store.get_card(run.picked_card_id)
            if card is not None:
                card_text = f"{card.claim}\n{card.lesson}"
                fallback_terms = [t for t in (card.claim, card.lesson) if t]

        selection = select_clips(
            cfg,
            run.date_tehran,
            run.run_id,
            active_clip_store,
            script_farsi=run.script_farsi or "",
            card_text=card_text,
            fallback_terms=fallback_terms,
            llm_fn=llm_fn,
            search_fn=search_fn,
            download_fn=download_fn,
            material_factory=material_factory,
            clip_count=clip_count,
            top_up_min=top_up_min,
        )

        run.clip_terms = list(selection.terms)
        run.clip_materials = [
            {
                "url": m.url,
                "duration": m.duration,
                "source_info": m.source_info if isinstance(m.source_info, dict) else {},
            }
            for m in selection.materials
        ]
        active_store.upsert_run(run)

    return Stage(name="clips", checkpoint="video_built", run=run_stage)


__all__ = [
    "MIN_CLIP_DURATION",
    "DEFAULT_CLIP_COUNT",
    "TERM_SYSTEM",
    "RANK_SYSTEM",
    "ClipRankError",
    "ClipSelection",
    "parse_json_array",
    "derive_scene_terms",
    "rank_clips",
    "candidates_from_materials",
    "recently_used_ids",
    "filter_candidates",
    "select_clips",
    "make_clips_stage",
]
