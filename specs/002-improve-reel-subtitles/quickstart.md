# Quickstart / Validation Guide: Improve Reel Subtitles for Instagram

**Feature**: `002-improve-reel-subtitles` | **Date**: 2026-10-16

Run guide proving the fixed 9:16 Instagram subtitle style works end-to-end, and that other aspect ratios are untouched. See [contracts/render-layer.md](./contracts/render-layer.md) for the behavior contract and [data-model.md](./data-model.md) for the field table.

## Prerequisites

- Python 3.11+ with project dependencies installed (`MoviePy`, `Pillow`, `numpy`, `loguru`).
- FFmpeg available on PATH (resolved via the project's `get_ffmpeg_binary` helper).
- A font present in `resource/fonts/` (e.g. `Vazirmatn-Regular.ttf` / `MicrosoftYaHeiBold.ttc`).
- Test media: one short audio (`audio.mp3`) and one video clip of each aspect (9:16, 16:9, 1:1) so encode paths can be exercised.

## 1. Unit-level validation (fast, no encode)

Run the subtitle render tests (scoped, per constitution Principle I):

```bash
# from repo root
python -m unittest test.services.test_instagram_subtitle_style -v
python -m unittest test.services.test_subtitle_background_settings -v
```

**Expected**:
- `test_instagram_subtitle_style` asserts the C-2 contract: a 9:16 `VideoParams` passed through `apply_instagram_subtitle_style` yields the forced field values; a 16:9 and a 1:1 params object are unchanged.
- `test_subtitle_background_settings` (existing) still passes — non-9:16 defaults and color-indistinguishability checks are unaltered.

## 2. End-to-end validation (visual)

Generate one 9:16 reel with subtitles enabled, then one 16:9 reel with the same (legacy) config, and compare subtitle appearance.

```bash
# 9:16 reel → should show the fixed style
python cli.py --video-aspect 9:16 --subtitle-enabled --stop-at video <subject>

# 16:9 reel → should show the caller/config defaults, NOT the forced style
python cli.py --video-aspect 16:9 --subtitle-enabled --stop-at video <subject>
```

Inspect the subtitle frames in each output MP4:

| Check | 9:16 reel | 16:9 reel |
|---|---|---|
| Subtitle block vertical position | ≈67% down (≈33% up from bottom) | config/legacy default (e.g. bottom) |
| Text color | white (#FFFFFF) | as configured |
| Background | semi-transparent black rounded (≈55% alpha) | as configured |
| Font size | ≥ 80 px | as configured |
| Entrance animation | subtle pop-spring (~180 ms) | as configured |

**Pass bar** (maps to Success Criteria):
- SC-001/SC-003: 9:16 reel subtitles sit above the bottom-UI zone and are white-on-black-rounded.
- SC-002: text is legible at 1080x1920 without zoom (80 px).
- SC-004: each segment animates in within ~180 ms with no black-frame/clipping artifact.
- Non-9:16 reel is visually unchanged from pre-feature behavior (no leakage).

## 3. Regression watch

- Confirm `test/services/test_subtitle_background_settings.py` stays green (it pins non-9:16 and color-contrast behavior).
- Confirm landscape/square tasks built via the API/CLI still honor their existing `config.toml` subtitle keys.

## Notes

- Do not run the full test suite as part of this feature (constitution Principle I).
- After any code change, run `graphify update .` (constitution Principle IV / AGENTS.md).
