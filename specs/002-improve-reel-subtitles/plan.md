# Implementation Plan: Improve Reel Subtitles for Instagram

**Branch**: `002-improve-reel-subtitles` | **Date**: 2026-10-16 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-improve-reel-subtitles/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command; its definition describes the execution workflow.

## Summary

For **9:16 portrait reels only**, force a fixed Instagram subtitle style at the render layer: subtitle block centered ≈67% down the frame, white text (#FFFFFF) on a semi-transparent black rounded background (#000000, alpha ≈140 / ~55%), font size 80, and a pop-spring (~180 ms) entrance animation. The style is applied unconditionally for 9:16 reels — user `config.toml` / task-request subtitle styling overrides are ignored for those reels. Landscape (16:9) and square (1:1) reels keep their existing configurable defaults. Implementation is confined to the subtitle stage of the video pipeline (`app/services/video.py` `create_text_clip` / `generate_video`), `app/models/schema.py` (`VideoParams`), and `config.toml` `[ui]` defaults; no FFmpeg or encoding changes.

## Technical Context

**Language/Version**: Python 3.11+ (project minimum per constitution)

**Primary Dependencies**: MoviePy 2.x (`TextClip`, `CompositeVideoClip`, `SubtitlesClip`), Pillow (`ImageFont`, `ImageDraw`, `Image`), numpy, loguru

**Storage**: N/A (no data persistence; subtitle style is a render-time concern)

**Testing**: `unittest` scoped to `test/services/test_subtitle_background_settings.py` (existing subtitle rendering tests) and a new `test/services/test_instagram_subtitle_style.py` for the override behavior. No full-suite runs (constitution Principle I).

**Target Platform**: Windows / Linux host running MoneyPrinterTurbo; output is 1080x1920 (9:16) MP4.

**Project Type**: existing multi-module Python service (video generation pipeline + WebUI + CLI + supervisor). This feature touches only the video/subtitle rendering module and its schema.

**Performance Goals**: subtitle rendering adds negligible time (text overlay only); pop-spring animation budget ≤ 180 ms per segment (already bounded by `_SUBTITLE_SPRING_DURATION_SECONDS`). No measurable impact on encode time.

**Constraints**:
- 9:16 only (spec clarification); landscape/square must remain unchanged.
- Semi-transparent background: black (#000000) at alpha 140 (~55%), rounded corners.
- No user-configurable override for 9:16 reels (FR-004).
- Existing `subtitle_background_enabled` / color / animation config keys must keep working for non-9:16 aspects.

**Scale/Scope**: one render path, one new module-level helper + schema defaults + config defaults; ≤ 1 new test file. Small, contained change.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Test-Scoped Execution | Pass | Only `test/services/test_instagram_subtitle_style.py` + `test_subtitle_background_settings.py` run; no full suite. |
| II. Trello-First Task Workflow | Pass (N/A at plan time) | The `/speckit.plan` design step does not require a Trello card. A matching card MUST exist before any `/speckit.tasks` execution in this epic. No card found for this specific subtitle-style feature yet; flag for task phase. |
| III. LLM Provider Abstraction | Pass | No LLM/media-provider integration added. |
| IV. Video Pipeline Integrity | Pass | Change is inside the existing subtitle stage (`create_text_clip`); stage boundary preserved; named helper `apply_instagram_subtitle_style(params)` exposes the I/O contract. |
| V. Observability & Error Propagation | Pass | `logger.info` at the point the override is applied, including the detected aspect. |

No gate violations; Complexity Tracking table remains empty.

## Project Structure

### Documentation (this feature)

```text
specs/002-improve-reel-subtitles/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
└── contracts/           # Phase 1 output (/speckit.plan command)
```

### Source Code (repository root)

```text
app/
├── models/schema.py       # VideoParams / SubtitleRequest defaults (9:16 fixed style fields)
└── services/video.py      # generate_video / create_text_clip: apply 9:16 override
config.toml                # [ui] subtitle defaults (documented; 9:16 override wins at render)
test/services/
├── test_instagram_subtitle_style.py   # NEW: override + position + color + animation assertions
└── test_subtitle_background_settings.py  # existing, must keep passing
```

**Structure Decision**: Single-project layout (Option 1). No new top-level modules; the feature is a focused edit to the existing subtitle render stage plus schema/config defaults and one new test file.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| (none) | (none) | (none) |
