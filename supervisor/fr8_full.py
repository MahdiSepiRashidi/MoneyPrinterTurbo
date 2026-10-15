"""FR-8 + FR-7 full-flow live run: pick card -> LLM script -> FR-5 approve ->
FR-6 TTS -> FR-8 real stock clips (config clip_source) + FR-7 BGM bed ->
MPT subtitle + final video with the music mixed under the narration.

Same chain as fr6_full.py, plus:
- FR-8: `clip_rank.select_clips` with its live default seams (MPT stock search
  for `[supervisor] clip_source` + `save_video` into storage/local_videos/).
  On failure the runner degrades to ffmpeg testsrc placeholder clips so a
  verification reel still builds.
- FR-7: `bgm_pexels.select_daily_bgm` picks the day's BGM (Pexels track when a
  key is configured, else the built-in resource/songs/ pool) and applies
  bgm_type="custom"/bgm_file/bgm_volume to VideoParams, so the existing mix
  path (app/services/video.py:1602-1639) mixes the bed under the narration.

Exits 0 on success. No MPT source files are modified.

    uv run python -X utf8 -m supervisor.fr8_full
"""

from __future__ import annotations

import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional
from uuid import uuid4
from zoneinfo import ZoneInfo

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "test"))


def main() -> int:
    os.chdir(REPO_ROOT)

    from app.models.schema import MaterialInfo, VideoParams
    from app.services import task as mpt_task
    from app.services import voice as mpt_voice
    from app.utils import utils

    from supervisor import bgm_pexels, clip_rank, flow, scriptgen
    from supervisor.config import load_supervisor_config
    from supervisor.daily import choose_hook_type
    from supervisor.store import (
        ClipUsageStore,
        DailyRun,
        DailyRunStore,
        HookRotationStore,
        IdeaCardStore,
        MusicUsageStore,
    )

    cfg = load_supervisor_config()
    print(f"clip_source={cfg.clip_source!r} tts_voice={cfg.tts_voice!r}")

    # --- step 1: pick an unused card ------------------------------------------
    idea_store = IdeaCardStore()
    unused = idea_store.unused(limit=100)
    if not unused:
        print("FAIL: no unused idea cards")
        return 1
    card = unused[0]
    print(f"picked card: {card.id} | {card.book} | {card.claim[:60]}...")

    today = datetime.now(ZoneInfo("Asia/Tehran")).date().isoformat()
    task_id = f"sup-full-{uuid4().hex[:8]}"
    print(f"task_id: {task_id} | date_tehran: {today}")

    store = DailyRunStore()
    run = DailyRun(
        run_id=f"full-{task_id[-8:]}",
        date_tehran=today,
        candidate_card_ids=[card.id],
        picked_card_id=card.id,
        picked_by="operator",
        checkpoint="cards_picked",
    )
    store.upsert_run(run)
    idea_store.mark_picked([card.id], run.run_id, today)

    # --- step 2: generate script via real LLM ---------------------------------
    hook_store = HookRotationStore()
    hook_type = choose_hook_type(today, hook_store=hook_store)
    print(f"hook_type: {hook_type}")

    from supervisor.llm import complete as real_llm

    result = scriptgen.generate_script(card, hook_type, recent_hooks=[], llm_fn=real_llm)
    print(f"script status: {result.status} | flags={result.flags}")
    if result.status != "ok" or not result.script_farsi:
        print("FAIL: script generation did not produce usable narration")
        return 1

    # --- step 3: apply + open the FR-5 gate (live demo) -------------------------
    # FR-005 makes the gate auto; this harness opens it directly to exercise FR-6/FR-8.
    scriptgen.apply_to_run(run, result, card, store=store, send_fn=lambda t: None,
                           hook_store=hook_store)
    run.checkpoint = "script_approved"
    store.upsert_run(run)
    print(f"checkpoint after FR-5 gate: {run.checkpoint}")
    assert run.checkpoint == "script_approved"

    # --- step 4: FR-6 TTS stage (real MPT seam, model fallback chain) ----------
    print("running FR-6 TTS stage ...")
    tts_stage = flow.make_tts_stage(cfg, store=store, idea_store=idea_store,
                                    hook_store=hook_store)
    for round_ in range(1, 6):
        print(f"TTS round {round_}:")
        try:
            tts_stage.run(run)
            break
        except flow.TTSApprovalHeld as exc:
            print(f"  held: {exc}")
            run = store.get_run(run.run_id)
            run.checkpoint = "script_approved"
            store.upsert_run(run)
            run = store.get_run(run.run_id)
            if run.checkpoint != "script_approved":
                print("FAIL: run gate not re-opened")
                return 1
        except Exception as exc:
            print(f"  TTS failed: {exc}")
            run = store.get_run(run.run_id)
            if run.narration_file:
                break
            if round_ == 5:
                raise
            time.sleep(30)

    if not run.narration_file:
        print("FAIL: no narration file produced")
        return 1
    audio_duration = mpt_voice.get_audio_duration(run.narration_file)
    print(f"narration: {run.narration_file} ({audio_duration:.1f}s)")

    # --- step 5: FR-8 clips (live) with testsrc fallback -----------------------
    import math as _math

    task_id_audio = run.narration_file.split("tasks")[-1].strip("\\/").split("\\")[0].split("/")[0]
    print(f"reusing TTS task dir for video build: {task_id_audio}")

    card_text = f"{card.claim}\n{card.lesson}"
    clips: Optional[clip_rank.ClipSelection] = None
    try:
        clips = clip_rank.select_clips(
            cfg, today, run.run_id, ClipUsageStore(),
            script_farsi=run.script_farsi, card_text=card_text,
        )
        print(f"FR-8: {len(clips.asset_ids)} clip(s) via {cfg.clip_source!r} "
              f"(ranked={clips.ranked}, terms={clips.terms})")
        for aid in clips.asset_ids:
            print(f"  asset {aid}")
    except clip_rank.ClipRankError as exc:
        print(f"FR-8 live selection failed ({exc}); using testsrc placeholders")

    # --- step 6: FR-7 BGM (Pexels when keyed, else built-in pool) ---------------
    bgm = bgm_pexels.select_daily_bgm(cfg, today, MusicUsageStore())
    print(f"FR-7: BGM {bgm.source} {bgm.track_id!r} ({bgm.mood!r}) -> {bgm.bgm_file}")

    # --- step 7: MPT subtitle + video ------------------------------------------
    from app.models.schema import VideoAspect, VideoConcatMode, VideoFitMode

    video_params = VideoParams(
        video_subject=f"IG Reel {today}",
        video_aspect=VideoAspect.portrait.value,
        video_script=run.script_farsi,
        video_language="fa",
        voice_name=cfg.tts_voice,
        voice_rate=1.0,
        subtitle_enabled=True,
        font_name="Vazirmatn-Regular.ttf",
        font_size=60,
        bgm_type="",
        bgm_volume=0.0,
        video_source="local",
        video_count=1,
    )
    video_params.video_concat_mode = VideoConcatMode.random
    video_params.video_fit_mode = VideoFitMode.cover

    if clips is not None:
        video_params.video_materials = clips.materials
        video_params.video_terms = " ".join(clips.terms)
    else:
        local_dir = utils.storage_dir("local_videos", create=True)
        import subprocess

        ffmpeg_bin = utils.get_ffmpeg_binary()
        clip_names = []
        for i in range(3):
            name = f"fr8full_clip_{i}.mp4"
            out_path = Path(local_dir) / name
            subprocess.run(
                [ffmpeg_bin, "-y", "-f", "lavfi",
                 "-i", "testsrc=size=1080x1920:rate=25:duration=5",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-t", "5", str(out_path)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            clip_names.append(name)
        video_params.video_materials = [
            MaterialInfo(provider="local", url=n, duration=5) for n in clip_names
        ]
        print("footage: 3 ffmpeg testsrc placeholders")

    # FR-7: the music bed under the narration (existing mix path in video.py).
    bgm.apply_to_params(video_params)
    print(f"mix: bgm_type={video_params.bgm_type!r} volume={video_params.bgm_volume} "
          f"file={video_params.bgm_file}")

    audio_file = run.narration_file
    audio_duration_int = _math.ceil(mpt_voice.get_audio_duration(audio_file))
    video_params.custom_audio_file = audio_file
    if not os.path.exists(audio_file):
        print("FAIL: TTS narration file missing")
        return 1

    from app.services.voice import SubMaker, populate_legacy_submaker_with_full_text

    sub_maker = populate_legacy_submaker_with_full_text(SubMaker(), run.script_farsi,
                                                        float(audio_duration_int))
    subtitle_path = mpt_task.generate_subtitle(task_id_audio, video_params,
                                                run.script_farsi, sub_maker, audio_file)
    print(f"subtitle: {subtitle_path or '<none>'}")

    materials = mpt_task.get_video_materials(task_id_audio, video_params, [],
                                              audio_duration_int or 0)
    if not materials:
        print("FAIL: no video materials")
        return 1
    print(f"materials: {len(materials)} clip(s)")

    print("encoding final video (9:16, Vazirmatn subtitles, BGM bed mixed) ...")
    final_paths, combined_paths, warnings = mpt_task.generate_final_videos(
        task_id_audio, video_params, materials, audio_file,
        (str(subtitle_path) if subtitle_path else ""), audio_duration_int,
    )
    if not final_paths:
        print(f"FAIL: no final video (warnings: {warnings})")
        return 1

    final = final_paths[0]
    size = os.path.getsize(final) if os.path.exists(final) else 0
    print(f"\n=== RESULT ===")
    print(f"final video: {final}")
    print(f"size: {size / 1e6:.2f} MB")
    print(f"narration: {audio_duration_int}s")
    print(f"footage: {'FR-8 ' + cfg.clip_source if clips else 'testsrc placeholders'}")
    print(f"bgm: {bgm.source} {bgm.track_id} @ volume {bgm.bgm_volume}")
    if warnings:
        print(f"warnings: {warnings}")
    print(f"status: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
