"""FR-7: daily Pexels Audio BGM with no-track-reuse-the-next-day.

Deterministic fetch, no AI (spec §6): the day's mood comes from the
``[supervisor] bgm_moods`` list by Tehran day-of-week index, the track is the
first Pexels audio search hit (``per_page=10``, spec §4 C1) whose id was not
used the previous day (``MusicUsageStore``), and the MP3 is downloaded into
``storage/bgm/`` (the user BGM dir whitelisted by ``bgm.resolve_bgm_file``;
the final filename is written directly, never a ``.bgm-upload-`` staging
name). The video build mixes the bed under the narration at
``[supervisor] bgm_volume`` through the existing custom-BGM path
(``get_bgm_file`` + the mix at ``app/services/video.py:1602-1639``), so no
``bgm.py`` changes. The used track id is logged in ``storage/music_usage.json``
under the run's Tehran date.

Fallback: when Pexels Audio is unavailable (no key, 401/403, 429, empty
results, download failure) a built-in song from ``resource/songs/`` is picked
instead — deterministic per date and also logged — so the no-reuse guarantee
holds across Pexels outages.

P-1c (plan §Proof): the live response shape (``tracks[].id/url/duration`` +
CC0 licensing, Concern #8) is coded to spec §4 C1 and is verified against the
operator's Pexels key once ``[app] pexels_api_keys`` is set in config.toml;
the read-only probe is ``python -m supervisor.bgm_poc``. Until then this
deployment selects tracks from the built-in pool by default.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

import requests
from loguru import logger

from supervisor.flow import Stage
from supervisor.store import DailyRun, DailyRunStore, MusicUsageStore

PEXELS_AUDIO_SEARCH_URL = "https://api.pexels.com/audio/search"
PER_PAGE = 10
SEARCH_TIMEOUT = (30, 60)
DOWNLOAD_TIMEOUT = (30, 300)
_COPY_CHUNK_BYTES = 1024 * 1024


class BgmPexelsError(RuntimeError):
    """The Pexels Audio path (search or download) could not deliver a track."""


@dataclass(frozen=True)
class BgmSelection:
    """The day's BGM decision: which file the video build mixes, and at what volume."""

    track_id: str        # Pexels track id, or "builtin:<filename>" for the fallback pool
    mood: str            # the deterministic mood searched for (or applied)
    source: str          # "pexels" | "builtin"
    bgm_type: str        # always "custom" — routed through the existing mix path
    bgm_file: str        # absolute path inside storage/bgm/ or resource/songs/
    bgm_volume: float

    def apply_to_params(self, params) -> None:
        """Set the three BGM fields on an MPT ``VideoParams`` (FR-7 card)."""
        params.bgm_type = self.bgm_type
        params.bgm_file = self.bgm_file
        params.bgm_volume = self.bgm_volume


# ---------------------------------------------------------------------------
# Deterministic mood + no-reuse selection
# ---------------------------------------------------------------------------

def mood_for_date(date_tehran: str, moods: Optional[list[str]]) -> str:
    """The day's mood: ``bgm_moods[Tehran day-of-week % len]`` (spec §6, no AI).

    Re-running for the same Tehran date always yields the same mood, so the
    daily fetch is deterministic and idempotent.
    """
    cleaned = [str(m).strip() for m in (moods or []) if str(m or "").strip()]
    if not cleaned:
        raise ValueError("[supervisor] bgm_moods is empty; the daily mood cannot be chosen")
    day = date.fromisoformat(str(date_tehran))
    return cleaned[day.weekday() % len(cleaned)]


def used_track_ids_on(music_store: MusicUsageStore, date_tehran: str) -> set[str]:
    """Every track id logged in ``music_usage.json`` for the day BEFORE
    ``date_tehran`` — the set the no-reuse rule keeps tomorrow's pick clear of."""
    previous_day = (date.fromisoformat(str(date_tehran)) - timedelta(days=1)).isoformat()
    return {
        str(r.get("pexels_audio_track_id"))
        for r in music_store.load()
        if r.get("used_date") == previous_day
    }


def pick_track(tracks: list[dict], used_yesterday: set[str]) -> Optional[dict]:
    """The first search result whose id was not used the previous day."""
    for track in tracks:
        if str(track.get("id")) not in used_yesterday:
            return track
    return None


def pick_builtin_track(
    date_tehran: str,
    used_yesterday: set[str],
    builtin_files: list[str],
) -> Optional[str]:
    """Deterministic built-in song: day-of-year index into the pool, rotated
    forward past any built-in logged for the previous day. Returns the path,
    or None when the pool is empty (the pool ships with the repo, so this is
    a genuine 'no BGM available' signal, not a normal case)."""
    files = list(builtin_files or [])
    if not files:
        return None
    index = date.fromisoformat(str(date_tehran)).toordinal() % len(files)
    for offset in range(len(files)):
        path = files[(index + offset) % len(files)]
        if f"builtin:{os.path.basename(path)}" not in used_yesterday:
            return path
    # The pool is exhausted (every built-in was logged yesterday); prefer a
    # reused bed over no music at all.
    return files[index]


# ---------------------------------------------------------------------------
# Pexels Audio API (spec §4 C1)
# ---------------------------------------------------------------------------

def parse_tracks(payload) -> list[dict]:
    """Normalize a Pexels audio search response into ``{id, url, duration, title}`` rows.

    Contract (spec §4 C1): ``200 -> {"tracks": [{id, url, duration, ...}]}``.
    Only rows with an id and a fetchable http(s) url survive; P-1c verifies
    the live field names against the operator's key.
    """
    tracks = payload.get("tracks") if isinstance(payload, dict) else None
    if not isinstance(tracks, list):
        return []
    rows: list[dict] = []
    for track in tracks:
        if not isinstance(track, dict):
            continue
        track_id = track.get("id")
        url = track.get("url")
        if track_id is None or not str(url or "").startswith(("http://", "https://")):
            continue
        rows.append(
            {
                "id": str(track_id),
                "url": str(url),
                "duration": track.get("duration"),
                "title": str(track.get("title") or ""),
            }
        )
    return rows


def pexels_api_keys() -> list[str]:
    """``[app] pexels_api_keys`` from MPT config — the same key list as the
    Pexels video material source (spec §4 C: 'same key as Pexels video')."""
    try:
        from app.config import config as mpt_config  # noqa: PLC0415 - keep MPT imports lazy

        raw = mpt_config.app.get("pexels_api_keys") or []
    except Exception:  # noqa: BLE001 - outside MPT there is simply no key
        return []
    if isinstance(raw, str):
        raw = [raw]
    return [str(k).strip() for k in raw if str(k).strip()]


def default_bgm_dir() -> str:
    """``storage/bgm`` — the user BGM dir whitelisted by ``resolve_bgm_file``."""
    from app.services.bgm import uploaded_bgm_dir  # noqa: PLC0415 - keep MPT imports lazy

    return uploaded_bgm_dir(create=True)


def default_builtin_files() -> list[str]:
    """The built-in ``resource/songs`` pool (MPT ships 29 files)."""
    from app.services.bgm import list_builtin_bgm_files  # noqa: PLC0415

    return list_builtin_bgm_files()


def _default_proxies() -> Optional[dict]:
    """MPT's ``[proxy]`` section (R-7 relay), like the Pexels video search."""
    try:
        from app.config import config as mpt_config  # noqa: PLC0415

        proxy = mpt_config.proxy or {}
    except Exception:  # noqa: BLE001
        return None
    out: dict[str, str] = {}
    if proxy.get("http"):
        out["http"] = str(proxy["http"])
    if proxy.get("https"):
        out["https"] = str(proxy["https"])
    return out or None


def _default_verify() -> bool:
    """MPT's ``[app] tls_verify`` (default True), like the Pexels video search."""
    try:
        from app.config import config as mpt_config  # noqa: PLC0415

        value = mpt_config.app.get("tls_verify", True)
    except Exception:  # noqa: BLE001
        return True
    if isinstance(value, str):
        return value.strip().lower() not in ("0", "false", "no", "off")
    return bool(value)


def search_tracks(
    mood: str,
    api_keys: list[str],
    *,
    proxies: Optional[dict] = None,
    verify: bool = True,
    session_factory=None,
) -> list[dict]:
    """GET ``audio/search?query=<mood>&per_page=10`` (spec §4 C1), trying the
    key list in order: 401/403 rotates to the next key, anything else raises
    ``BgmPexelsError`` (429 rate-limit included) so the caller can fall back."""
    fetch = session_factory or requests
    last_status: Optional[int] = None
    for key in api_keys:
        try:
            response = fetch.get(
                PEXELS_AUDIO_SEARCH_URL,
                params={"query": mood, "per_page": PER_PAGE},
                headers={"Authorization": key},
                proxies=proxies,
                verify=verify,
                timeout=SEARCH_TIMEOUT,
            )
        except Exception as exc:  # noqa: BLE001 - network errors fall back to built-in
            raise BgmPexelsError(
                f"pexels audio search failed for mood {mood!r}: {exc}"
            ) from exc
        if response.status_code in (401, 403):
            last_status = response.status_code
            continue
        if response.status_code != 200:
            raise BgmPexelsError(
                f"pexels audio search returned HTTP {response.status_code} "
                f"for mood {mood!r} (429 = rate-limited; falling back to the built-in pool)"
            )
        return parse_tracks(response.json())
    raise BgmPexelsError(
        f"pexels audio search rejected all {len(api_keys)} key(s) with HTTP {last_status}"
    )


def download_track(
    track: dict,
    dest_dir: str,
    *,
    proxies: Optional[dict] = None,
    verify: bool = True,
    session_factory=None,
    timeout=DOWNLOAD_TIMEOUT,
) -> str:
    """Stream the track's MP3 into ``dest_dir`` under the deterministic final
    name ``pexels-<id>.mp3`` (never a ``.bgm-upload-`` staging name) and
    return the absolute path. An existing non-empty download is reused, so a
    same-day re-run makes no second fetch."""
    fetch = session_factory or requests
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    final = dest / f"pexels-{track['id']}.mp3"
    if final.exists() and final.stat().st_size > 0:
        return str(final)

    partial = dest / f".bgm-download-{track['id']}.part"
    try:
        with fetch.get(
            track["url"],
            stream=True,
            proxies=proxies,
            verify=verify,
            timeout=timeout,
        ) as response:
            response.raise_for_status()
            with open(partial, "wb") as handle:
                for chunk in response.iter_content(chunk_size=_COPY_CHUNK_BYTES):
                    if chunk:
                        handle.write(chunk)
        if partial.stat().st_size <= 0:
            raise BgmPexelsError(f"pexels audio download was empty: track {track['id']}")
        os.replace(partial, final)
    except BgmPexelsError:
        partial.unlink(missing_ok=True)
        raise
    except Exception as exc:  # noqa: BLE001 - any fetch failure falls back to built-in
        partial.unlink(missing_ok=True)
        raise BgmPexelsError(
            f"pexels audio download failed for track {track['id']}: {exc}"
        ) from exc
    return str(final)


# ---------------------------------------------------------------------------
# Daily selection (Pexels first, built-in fallback) + FR-13 stage
# ---------------------------------------------------------------------------

def select_pexels_track(
    cfg,
    date_tehran: str,
    music_store: MusicUsageStore,
    *,
    api_keys: Optional[list[str]] = None,
    search_fn=None,
    download_fn=None,
    bgm_dir: Optional[str] = None,
    proxies: Optional[dict] = None,
    verify: Optional[bool] = None,
) -> dict:
    """The Pexels-only path: mood -> search -> no-reuse pick -> download.

    Raises ``BgmPexelsError`` when any step cannot deliver a track; the
    chosen track id is logged in ``music_usage.json`` under ``date_tehran``
    only after the download succeeds."""
    mood = mood_for_date(date_tehran, getattr(cfg, "bgm_moods", None))
    keys = list(api_keys) if api_keys is not None else pexels_api_keys()
    if not keys:
        raise BgmPexelsError("[app] pexels_api_keys is empty; no Pexels Audio key configured")

    used_yesterday = used_track_ids_on(music_store, date_tehran)
    tracks = (search_fn or (
        lambda m: search_tracks(m, keys, proxies=proxies, verify=verify if verify is not None else _default_verify())
    ))(mood)
    if not tracks:
        raise BgmPexelsError(f"pexels audio search returned no tracks for mood {mood!r}")
    track = pick_track(tracks, used_yesterday)
    if track is None:
        raise BgmPexelsError(
            f"all {len(tracks)} pexels tracks for mood {mood!r} were already used the previous day"
        )

    download = download_fn or (
        lambda t: download_track(t, bgm_dir or default_bgm_dir(),
                                 proxies=proxies, verify=verify if verify is not None else _default_verify())
    )
    path = download(track)
    music_store.add(track["id"], date_tehran)
    return {**track, "path": path}


def select_daily_bgm(
    cfg,
    date_tehran: str,
    music_store: MusicUsageStore,
    *,
    api_keys: Optional[list[str]] = None,
    search_fn=None,
    download_fn=None,
    bgm_dir: Optional[str] = None,
    proxies: Optional[dict] = None,
    verify: Optional[bool] = None,
    builtin_files_fn=None,
) -> BgmSelection:
    """FR-7 entry point: today's BGM bed, Pexels first, built-in fallback.

    Pexels unavailability (no key, rejected/rate-limited, empty results,
    download failure) falls back to ``resource/songs/``; both sources log
    their track id in ``music_usage.json`` so the next day's pick avoids it.
    ``bgm_type`` is always ``custom`` and ``bgm_volume`` is ``cfg.bgm_volume``
    (default 0.2) — the existing mix path in ``app/services/video.py``."""
    mood = mood_for_date(date_tehran, getattr(cfg, "bgm_moods", None))
    volume = float(getattr(cfg, "bgm_volume", 0.2))

    try:
        track = select_pexels_track(
            cfg, date_tehran, music_store,
            api_keys=api_keys, search_fn=search_fn, download_fn=download_fn,
            bgm_dir=bgm_dir, proxies=proxies, verify=verify,
        )
        selection = BgmSelection(
            track_id=track["id"], mood=mood, source="pexels",
            bgm_type="custom", bgm_file=track["path"], bgm_volume=volume,
        )
    except BgmPexelsError as exc:
        logger.warning("FR-7: pexels BGM unavailable ({}); falling back to resource/songs/", exc)
        builtin_files = builtin_files_fn() if builtin_files_fn is not None else default_builtin_files()
        built_in = pick_builtin_track(date_tehran, used_track_ids_on(music_store, date_tehran), builtin_files)
        if built_in is None:
            raise BgmPexelsError(
                "no BGM available: pexels is down and the built-in pool is empty"
            ) from exc
        music_store.add(f"builtin:{os.path.basename(built_in)}", date_tehran)
        selection = BgmSelection(
            track_id=f"builtin:{os.path.basename(built_in)}", mood=mood, source="builtin",
            bgm_type="custom", bgm_file=built_in, bgm_volume=volume,
        )

    logger.info(
        "FR-7: {} BGM selected: {} '{}' ({}) -> {}",
        date_tehran, selection.source, selection.mood, selection.track_id, selection.bgm_file,
    )
    return selection


def make_bgm_stage(
    cfg,
    *,
    store: Optional[DailyRunStore] = None,
    music_store: Optional[MusicUsageStore] = None,
    search_fn=None,
    download_fn=None,
    api_keys: Optional[list[str]] = None,
    proxies: Optional[dict] = None,
    verify: Optional[bool] = None,
    bgm_dir: Optional[str] = None,
    builtin_files_fn=None,
) -> Stage:
    """FR-7 stage: the deterministic daily BGM fetch inside the FR-13 engine.

    BGM selection depends only on the day (mood rotation + no-reuse log), not
    on the script, so the stage is idempotent per Tehran date and safe to
    re-run on resume. It records the decision on the run
    (``bgm_file`` / ``bgm_track_id``); the FR-9 build stage applies it to
    ``VideoParams`` via ``BgmSelection.apply_to_params``. A run whose
    ``bgm_file`` already exists on disk skips the re-selection entirely
    (no duplicate Pexels call on a same-day resume).

    P-1c note: until the operator's ``pexels_api_keys`` is configured the
    Pexels path raises and the built-in pool serves every day.
    """

    def run_stage(run: DailyRun) -> None:
        active_store = store or DailyRunStore()
        active_music = music_store or MusicUsageStore()

        if run.bgm_file and os.path.exists(run.bgm_file):
            logger.info(
                "FR-7: run {} reusing already-selected BGM {}", run.run_id, run.bgm_file
            )
            return

        selection = select_daily_bgm(
            cfg, run.date_tehran, active_music,
            api_keys=api_keys, search_fn=search_fn, download_fn=download_fn,
            bgm_dir=bgm_dir, proxies=proxies, verify=verify,
            builtin_files_fn=builtin_files_fn,
        )
        run.bgm_file = selection.bgm_file
        run.bgm_track_id = selection.track_id
        active_store.upsert_run(run)

    return Stage(name="bgm", checkpoint="video_built", run=run_stage)


__all__ = [
    "BgmPexelsError",
    "BgmSelection",
    "PEXELS_AUDIO_SEARCH_URL",
    "PER_PAGE",
    "mood_for_date",
    "used_track_ids_on",
    "pick_track",
    "pick_builtin_track",
    "parse_tracks",
    "pexels_api_keys",
    "default_bgm_dir",
    "default_builtin_files",
    "search_tracks",
    "download_track",
    "select_pexels_track",
    "select_daily_bgm",
    "make_bgm_stage",
]
