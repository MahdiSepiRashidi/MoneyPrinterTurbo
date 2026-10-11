"""FR-8 retry runner: real Pixabay footage for the 2026-10-06 test reel.

Re-runs ONLY the footage step of supervisor/fr8_full.py (task sup-full-5870b3de),
reusing that run's exact TTS narration and its LLM scene terms, then rebuilds
the final video with real stock clips:

- Same audio: storage/tasks/sup-full-5870b3de/audio.mp3 (no new TTS call).
- Same terms: the 4 scene phrases saved on the run (identical candidate pool).
- Smaller tiers first: MPT's search picks the largest matching Pixabay tier,
  which is what timed out over the SOCKS5 relay (MPT save_video caps the read
  at 240s). This runner re-queries the raw Pixabay API for the selected asset
  ids, walks the tiers from smallest to largest, and downloads with a 30-minute
  read timeout, validating each file (duration probe) before accepting it.
- Same BGM decision as the original run (deterministic per Tehran date).

Exits 0 on success. No MPT source files are modified.

    uv run python -X utf8 -m supervisor.fr8_retry
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path
from uuid import uuid4

import requests

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "test"))

ORIGINAL_TASK_ID = "sup-full-5870b3de"
RUN_ID = f"full-{ORIGINAL_TASK_ID[-8:]}"
# The 4 LLM scene phrases from the original run's log (the DailyRun only
# persists clip_terms when the clips stage runs; this runner re-uses them).
SCENE_TERMS = [
    "safe environment trust comfort",
    "person listening calmly in conversation",
    "warm friendly social interaction",
    "feeling secure and relaxed indoors",
]
CLIP_COUNT = 8          # ~63s of reel needs fewer unique clips (MPT loops them)
DOWNLOAD_TIMEOUT = (60, 1800)  # 30-minute read: complete a slow relay transfer


def _pixabay_key() -> str:
    from app.config import config as mpt_config

    keys = mpt_config.app.get("pixabay_api_keys") or []
    if isinstance(keys, str):
        keys = [keys]
    if not keys:
        raise SystemExit("no pixabay_api_keys configured")
    return str(keys[0])


def _proxies():
    from app.config import config as mpt_config

    proxy = mpt_config.proxy or {}
    out = {}
    if proxy.get("http"):
        out["http"] = str(proxy["http"])
    if proxy.get("https"):
        out["https"] = str(proxy["https"])
    return out or None


def _tiers_for_term(term: str) -> dict[str, list[str]]:
    """Raw Pixabay API: asset id -> tier urls, smallest first (the fix for the
    large-tier relay timeouts)."""
    url = "https://pixabay.com/api/videos/"
    response = requests.get(
        url,
        params={"q": term, "key": _pixabay_key(), "per_page": 50, "video_type": "all"},
        proxies=_proxies(),
        timeout=(30, 120),
    )
    response.raise_for_status()
    out: dict[str, list[str]] = {}
    for hit in response.json().get("hits", []):
        videos = hit.get("videos")
        if not isinstance(videos, dict):
            continue

        def size(item):
            try:
                return int(item.get("size") or 0)
            except (TypeError, ValueError):
                return int(item.get("width") or 0) * int(item.get("height") or 0)

        urls = [
            (size(item), str(item.get("url") or ""))
            for item in videos.values()
            if isinstance(item, dict) and item.get("url")
        ]
        urls.sort(key=lambda pair: pair[0])
        out[str(hit.get("id"))] = [u for _, u in urls]
    return out


def main() -> int:
    os.chdir(REPO_ROOT)

    from app.services import task as mpt_task
    from app.services import voice as mpt_voice
    from app.utils import utils

    from supervisor import bgm_pexels, clip_rank
    from supervisor.config import load_supervisor_config
    from supervisor.clip_rank import RANK_SYSTEM, TERM_SYSTEM
    from supervisor.store import ClipUsageStore, DailyRunStore, MusicUsageStore
    from supervisor.llm import complete as real_llm

    cfg = load_supervisor_config()
    store = DailyRunStore()
    run = store.get_run(RUN_ID)
    if run is None:
        print(f"FAIL: original run {RUN_ID} not found")
        return 1
    audio_file = run.narration_file
    if not audio_file or not os.path.exists(audio_file):
        print("FAIL: original TTS narration missing (the exact-audio requirement)")
        return 1
    audio_duration = int(math.ceil(mpt_voice.get_audio_duration(audio_file)))
    print(f"reusing exact TTS audio: {audio_file} ({audio_duration}s)")
    print(f"scene terms (from the original run's log): {SCENE_TERMS}")

    # ---- tier-aware downloader (smallest first, 30-minute read timeout) -----
    tier_cache: dict[str, dict[str, list[str]]] = {}

    def download_tier_aware(material) -> str:
        from app.services import material as mpt_material

        term = (material.source_info or {}).get("search_term") or SCENE_TERMS[0]
        asset_id = str((material.source_info or {}).get("asset_id"))
        if term not in tier_cache:
            tier_cache[term] = _tiers_for_term(term)
        candidates = list(tier_cache[term].get(asset_id, []))
        if material.url not in candidates:
            candidates.append(material.url)  # the tier MPT originally picked

        local_dir = utils.storage_dir("local_videos", create=True)
        last_error: Exception | None = None
        for tier_url in candidates:
            video_path = f"{local_dir}/vid-{utils.md5(tier_url.split('#', 1)[0])}.mp4"
            if os.path.exists(video_path) and os.path.getsize(video_path) > 0:
                mpt_material._get_downloaded_video_duration(video_path)  # validate
                print(f"  asset {asset_id}: cache hit {Path(video_path).name}")
                return video_path
            temp_path = ""
            try:
                import tempfile

                with tempfile.NamedTemporaryFile(
                    mode="wb", prefix=f".{Path(video_path).name}-", suffix=".mp4",
                    dir=local_dir, delete=False,
                ) as handle, requests.get(
                    tier_url,
                    headers={"User-Agent": "Mozilla/5.0"},
                    proxies=_proxies(),
                    verify=True,
                    timeout=DOWNLOAD_TIMEOUT,
                    stream=True,
                ) as response:
                    response.raise_for_status()
                    temp_path = handle.name
                    for chunk in response.iter_content(chunk_size=1024 * 1024):
                        if chunk:
                            handle.write(chunk)
                if os.path.getsize(temp_path) == 0:
                    raise ValueError("empty download")
                mpt_material._get_downloaded_video_duration(temp_path)
                os.replace(temp_path, video_path)
                temp_path = ""
                print(f"  asset {asset_id}: downloaded {tier_url.split('/')[-1][:24]}… "
                      f"({os.path.getsize(video_path) / 1e6:.1f} MB)")
                return video_path
            except Exception as exc:  # noqa: BLE001 - try the next tier
                last_error = exc
                if temp_path:
                    Path(temp_path).unlink(missing_ok=True)
                print(f"  asset {asset_id}: tier failed ({exc}); trying next")
        raise RuntimeError(f"all tiers failed for asset {asset_id}: {last_error}")

    # ---- FR-8 selection with the original terms + LLM ranking re-attempt ----
    def llm(system, user):
        if system == TERM_SYSTEM:
            return json.dumps(SCENE_TERMS)  # identical search to the original run
        return real_llm(system, user)

    selection = clip_rank.select_clips(
        cfg, run.date_tehran, run.run_id, ClipUsageStore(),
        script_farsi=run.script_farsi or "",
        card_text="",
        fallback_terms=SCENE_TERMS,
        llm_fn=llm,
        download_fn=download_tier_aware,
        clip_count=CLIP_COUNT,
    )
    print(f"FR-8: kept {len(selection.asset_ids)} real clip(s) "
          f"(ranked={selection.ranked}) ids={selection.asset_ids}")
    if not selection.asset_ids:
        print("FAIL: no real clips downloaded")
        return 1

    # ---- FR-7 BGM (deterministic per date: same track as the original run) ----
    bgm = bgm_pexels.select_daily_bgm(cfg, run.date_tehran, MusicUsageStore())
    print(f"FR-7: BGM {bgm.source} {bgm.track_id} -> {bgm.bgm_file}")

    # ---- video build: new task dir, exact same audio + the original subtitles ----
    from app.models.schema import MaterialInfo, VideoAspect, VideoConcatMode, VideoFitMode, VideoParams

    task_id = f"sup-retry-{uuid4().hex[:8]}"
    video_params = VideoParams(
        video_subject=f"IG Reel {run.date_tehran} (real footage retry)",
        video_aspect=VideoAspect.portrait.value,
        video_script=run.script_farsi or "",
        video_language="fa",
        voice_name=cfg.tts_voice,
        voice_rate=1.0,
        subtitle_enabled=True,
        font_name="Vazirmatn-Regular.ttf",
        font_size=60,
        video_source="local",
        video_count=1,
    )
    video_params.video_concat_mode = VideoConcatMode.random
    video_params.video_fit_mode = VideoFitMode.cover
    selection.apply_to_params(video_params)
    bgm.apply_to_params(video_params)
    video_params.custom_audio_file = audio_file

    old_task = REPO_ROOT / "storage" / "tasks" / ORIGINAL_TASK_ID
    subtitle_path = old_task / "subtitle.srt"
    if not subtitle_path.exists():
        print("FAIL: original subtitle.srt missing")
        return 1

    materials = mpt_task.get_video_materials(task_id, video_params, [], audio_duration)
    if not materials:
        print("FAIL: no video materials")
        return 1
    print(f"materials: {len(materials)} clip(s)")

    print("encoding final video (real footage + BGM bed) ...")
    final_paths, _combined, warnings = mpt_task.generate_final_videos(
        task_id, video_params, materials, audio_file,
        str(subtitle_path), audio_duration,
    )
    if not final_paths:
        print(f"FAIL: no final video (warnings: {warnings})")
        return 1

    final = final_paths[0]
    size = os.path.getsize(final) if os.path.exists(final) else 0
    print(f"\n=== RESULT ===")
    print(f"final video: {final}")
    print(f"size: {size / 1e6:.2f} MB")
    print(f"narration: {audio_duration}s (exact audio from {ORIGINAL_TASK_ID})")
    print(f"footage: {len(selection.asset_ids)} real Pixabay clip(s): {selection.asset_ids}")
    print(f"bgm: {bgm.source} {bgm.track_id} @ volume {bgm.bgm_volume}")
    if warnings:
        print(f"warnings: {warnings}")
    print("status: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
