# Contracts: Improve Reel Subtitles for Instagram

**Feature**: `002-improve-reel-subtitles` | **Date**: 2026-10-16

This feature exposes no new external API endpoint. The "interface" that matters is the **render-layer behavior contract** on the existing `generate_video` entry point and the new helper it calls. The contract below is the behavioral specification that tests and downstream callers rely on.

## C-1: `apply_instagram_subtitle_style(params) -> params`

New module-level helper in `app/services/video.py`.

- **Precondition**: `params` is a `VideoParams` (or duck-typed equivalent with the subtitle fields).
- **Effect**: idempotently sets the fixed 9:16 Instagram subtitle style (see `data-model.md` field table). No I/O, no allocation, no exceptions under normal operation.
- **Idempotence**: calling it twice yields the same result; `font_size` uses `max(existing, 80)` so repeated calls never shrink the value.
- **Return**: the same `params` object (mutated in place), so callers need not reassign.

## C-2: `generate_video(..., params)` behavior change

Existing signature unchanged. New behavior:

- **When** `VideoAspect(params.video_aspect) == VideoAspect.portrait` **and** `params.subtitle_enabled` is truthy:
  - `apply_instagram_subtitle_style(params)` is invoked **once**, at the top of the function, before any text clip is created.
  - A structured `logger.info` line records the detected aspect and that the fixed style was applied (Principle V observability).
- **Otherwise** (non-9:16, or subtitles disabled): no mutation; `params` fields pass through unchanged.

**Guarantees** (assertable in tests):
1. 9:16 + subtitles on ⇒ after `generate_video` begins, `params.subtitle_position == "custom"`, `params.custom_position == 67.0`, `params.text_fore_color == "#FFFFFF"`, `params.text_background_color == "#000000"`, `params.rounded_subtitle_background is True`, `params.subtitle_animation == "pop_spring"`, `params.font_size >= 80`.
2. 16:9 or 1:1 ⇒ none of the above fields are forced; caller-provided values are preserved.
3. `generate_video` with subtitles disabled does not mutate `params` (idempotent no-op).

## C-3: Position geometry (from research Q1)

For a 9:16 output of height `H` and a subtitle block of height `h`, the block top is placed at:

```
top_y = (H - h) * (custom_position / 100)   # custom_position = 67
```

equivalent to "≈67% down the frame, ≈33% up from the bottom", matching `video.py:1553` existing math. No new geometry code; the constant `67.0` is the only new value.

## C-4: Background rendering (from research Q3)

With `rounded_subtitle_background = True` and `text_background_color = "#000000"`, the existing rounded branch (`video.py:1444`) renders a black rounded rectangle at **alpha 140 (~55%)** via `_rounded_subtitle_background_clip`. This satisfies SC-003 with no new rendering code.

## Non-goals (contract boundary)

- No change to `cli.py` position whitelist, WebUI i18n keys, or FFmpeg/encode arguments.
- No new user-facing config key for the style.
- No change to landscape/square subtitle behavior.
