"""FR-8 relevance diagnostic: inspect where footage relevance leaks for a run.

Usage:
    uv run python -X utf8 supervisor/diagnose_clips.py <run_id> [--rerun]

Prints, in order:
  1. The stored terms + the idea-card text they were derived from.
  2. The candidate pool that the LLM ranking had to choose from
     (title / duration / asset_id) per search term.
  3. The raw LLM ranking response (so we can see whether it returned usable
     asset ids, or paraphrased/failed).
  4. Which clips were actually selected + their titles.

--rerun: re-derive terms + re-search + re-rank live (uses the configured LLM)
         instead of reading the stored decision. Without it, this only reads
         the persisted run and the candidate pool is re-fetched per stored term.

This is read-only: it never downloads or posts. It just surfaces enough to
judge whether the problem is keyword generation, the candidate pool, or the
LLM ranking step.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def _store_rows():
    rows = json.load(open("storage/daily_runs.json", encoding="utf-8"))
    return {r["run_id"]: r for r in rows}


def _card_for(run: dict, picked_id: str):
    try:
        cards = json.load(open("storage/idea_cards.json", encoding="utf-8"))
    except FileNotFoundError:
        return None
    for c in cards:
        if c.get("id") == picked_id:
            return c
    return None


def _re_fetch_candidates(terms, source: str, min_duration: int = 5):
    """Re-run MPT's search per term and return {term: [candidates]}."""
    from app.services.material import (
        search_videos_coverr,
        search_videos_pexels,
        search_videos_pixabay,
    )

    searches = {
        "pexels": search_videos_pexels,
        "pixabay": search_videos_pixabay,
        "coverr": search_videos_coverr,
    }
    search = searches.get(source, search_videos_pexels)

    pool: dict[str, list[dict]] = {}
    for term in terms:
        try:
            mats = search(term, min_duration, "9:16") or []
        except Exception as exc:  # noqa: BLE001
            print(f"  [search {term!r} failed: {exc}]")
            mats = []
        rows = []
        for m in mats:
            si = m.source_info if isinstance(m.source_info, dict) else {}
            rows.append(
                {
                    "asset_id": si.get("asset_id"),
                    "title": str(si.get("title") or "")[:80],
                    "description": str(si.get("description") or "")[:120],
                    "duration": m.duration,
                }
            )
        pool[term] = rows
    return pool


def _raw_rank_response(terms, candidates, limit: int) -> str:
    """Call the LLM ranking seam exactly as clip_rank does, and return the raw
    response string so we can see what the model actually produced."""
    from supervisor.clip_rank import RANK_SYSTEM, parse_json_array
    from supervisor.llm import complete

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
    user = f"Terms: {terms}\n\nClips:\n{json.dumps(rows, ensure_ascii=False)}"
    raw = complete(RANK_SYSTEM.format(limit=limit), user)
    parsed = parse_json_array(raw)
    print(f"  raw response (first 400 chars): {raw[:400]!r}")
    print(f"  parsed array: {parsed[:limit]!r} (length {len(parsed)})")
    return raw


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run_id")
    ap.add_argument(
        "--rerun",
        action="store_true",
        help="re-derive terms + re-search + re-rank live (uses configured LLM)",
    )
    ap.add_argument("--clip-count", type=int, default=18)
    args = ap.parse_args()

    rows = _store_rows()
    if args.run_id not in rows:
        print(f"run {args.run_id} not found in storage/daily_runs.json")
        return 1
    run = rows[args.run_id]

    print("=" * 70)
    print(f"run {args.run_id}  ({run.get('date_tehran')})  checkpoint={run.get('checkpoint')}")
    print("=" * 70)

    # 1. Terms + the source text they came from.
    terms = run.get("clip_terms") or []
    print(f"\n[1] Stored clip_terms: {terms}")
    card = _card_for(run, run.get("picked_card_id") or "")
    if card:
        print(f"    idea-card claim: {card.get('claim')!r}")
        print(f"    idea-card lesson: {card.get('lesson')!r}")
    script = (run.get("script_farsi") or "")[:300]
    print(f"    script_farsi (first 300): {script!r}")

    # 2. Candidate pool.
    print(f"\n[2] Candidate pool (what the LLM ranking could choose from):")
    if not terms:
        print("    no stored terms — nothing to fetch.")
    else:
        pool = _re_fetch_candidates(terms, source="pixabay")
        for term, cands in pool.items():
            print(f"  term {term!r} -> {len(cands)} candidates")
            for c in cands[:5]:
                print(
                    f"     id={c['asset_id']} dur={c['duration']} title={c['title']!r}"
                )

    # 3. Raw LLM ranking response (only with --rerun; needs the live LLM).
    if args.rerun:
        from supervisor.clip_rank import parse_json_array  # noqa: F401

        all_cands = []
        for term, cands in pool.items():
            for c in cands:
                if c["asset_id"] is not None:
                    c = dict(c)
                    c["asset_id"] = str(c["asset_id"])
                    all_cands.append(c)
        # de-dup by asset_id, keep first
        seen: set[str] = set()
        uniq = []
        for c in all_cands:
            key = str(c["asset_id"])
            if key in seen:
                continue
            seen.add(key)
            uniq.append(c)
        print(f"\n[3] Raw LLM ranking response over {len(uniq)} deduped candidates:")
        _raw_rank_response(terms, uniq, args.clip_count)

        # 4. What was actually selected + its titles (from the pool).
        print("\n[4] Selected clips (stored clip_materials):")
        mats = run.get("clip_materials") or []
        by_id = {str(c["asset_id"]): c for c in uniq}
        for i, m in enumerate(mats):
            si = m.get("source_info") or {}
            aid = str(si.get("asset_id"))
            info = by_id.get(aid, {})
            print(f"  [{i}] asset_id={aid} title={info.get('title')!r} duration={m.get('duration')}")
    else:
        print("\n[3] (skip: add --rerun to capture the raw LLM ranking response)")
        print("\n[4] Selected clips (stored clip_materials):")
        mats = run.get("clip_materials") or []
        for i, m in enumerate(mats):
            si = m.get("source_info") or {}
            print(
                f"  [{i}] asset_id={si.get('asset_id')} title={str(si.get('title') or '')[:80]!r} "
                f"duration={m.get('duration')}"
            )

    print("\n--- How to read this ---")
    print("• If [1] terms don't capture the scene -> the leak is KEYWORD GENERATION.")
    print("• If terms are right but [2] pool has no relevant clips -> the source's")
    print("  catalog is the limit (Pixabay keyword match), ranking can't fix that.")
    print("• If [2] pool HAS relevant clips but [3] raw response ignored them -> the")
    print("  leak is the LLM RANKING (prompt or the model not echoing ids).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
