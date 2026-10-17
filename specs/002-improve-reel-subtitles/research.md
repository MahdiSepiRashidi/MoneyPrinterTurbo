# Research & Technical Context: Improve Reel Subtitles for Instagram

**Feature**: `002-improve-reel-subtitles` | **Date**: 2026-10-16 | **Status**: Resolved

All NEEDS CLARIFICATION items from Technical Context are resolved below. No unresolved clarifications remain.

## Q1: How to represent the ≈67%-down subtitle position

**Decision**: Model it as the existing `subtitle_position = "custom"` value with `custom_position = 67.0`, i.e. a named constant `_IG_SUBTITLE_TOP_PCT = 67.0`. Do **not** add a new named position value.

**Rationale**:
- `app/services/video.py:1553` (`create_text_clip`) already computes the clip top for a percentage: `custom_y = (video_height - _clip.h) * (custom_position / 100)`. `custom_position = 67` places the clip top at 67% of the available height (above the bottom edge), which is exactly the "≈67% down the frame, ≈33% up from the bottom" target and stays clear of the bottom UI.
- `custom_position` is already a `float` on `VideoParams` (`schema.py:149`, default 70.0) and is validated by `cli.py` (`_subtitle_position` must equal `"custom"` when `custom_position` is set — `cli.py:808`). Reusing it avoids touching the position-value whitelist in `cli.py:136` and the `create_text_clip` branching.
- Reuse keeps the change surface minimal and preserves the exact existing geometry behavior that is already tested.

**Alternatives considered**:
- Add a new named position value (e.g. `"instagram_safe"`): rejected — requires updating the `cli.py` position whitelist, the `create_text_clip` elif-chain, `schema.py` comments, and WebUI i18n labels for every locale; more churn for identical geometry.
- Hardcode a pixel offset in `create_text_clip`: rejected — not resolution-proportional; would break if output resolution changes.

## Q2: Where to apply the 9:16-only override

**Decision**: Add a single module-level function `apply_instagram_subtitle_style(params: VideoParams) -> VideoParams` in `app/services/video.py`. Call it at the top of `generate_video(...)` **only** when `params.video_aspect == VideoAspect.portrait` (9:16) and `params.subtitle_enabled` is true. Because `create_text_clip` reads `params.*` lazily (it is a closure over `params`), mutating the fields on the same `params` object is sufficient — no refactoring of the render path is needed.

**Rationale**:
- One choke point. `generate_video` is the single render entry used by both the task pipeline and the API; applying the override there guarantees every 9:16 reel is styled.
- Aspect check is trivial: `params.video_aspect` is a `VideoAspect` enum; `VideoAspect.portrait.value == "9:16"`.
- The override is a pure, idempotent field assignment (safe to run once, no side effects on non-subtitle fields).
- Keeps the pipeline stage boundary intact (Principle IV) and the helper has a named I/O contract.

**Alternatives considered**:
- Apply in `create_text_clip`: rejected — called once per subtitle segment; the override should run once per video.
- Apply in the task orchestrator / supervisor only: rejected — would miss API and CLI paths; the feature must apply to *every* 9:16 reel regardless of entry point.
- Gate on `config` flag: rejected — FR-004 says the style is unconditional for 9:16, no user toggle.

**Sub-decision — which fields to force** (all idempotent, set only when aspect is 9:16):
| Field | Forced value | Notes |
|---|---|---|
| `subtitle_position` | `"custom"` | enables percentage positioning |
| `custom_position` | `67.0` | ≈67% down (Q1) |
| `text_fore_color` | `"#FFFFFF"` | white |
| `text_background_color` | `"#000000"` | semi-transparent black base |
| `rounded_subtitle_background` | `True` | rounded corners (existing `_rounded_subtitle_background_clip`) |
| `subtitle_animation` | `"pop_spring"` | 180 ms entrance (FR-005) |
| `font_size` | `80` | FR-002 (max of current value and 80, to never shrink) |
| `subtitle_enabled` | `True` | guarantees style applies when subtitles are requested |

## Q3: How the "semi-transparent black" background is produced

**Decision**: Force `rounded_subtitle_background = True` + `text_background_color = "#000000"`. The existing rounded-background path (`video.py:1444-1486`) already calls `_rounded_subtitle_background_clip(..., color=bg_color, alpha=140, radius=...)`, i.e. black at alpha 140 ≈ 55% — which is within the spec's "~55-60% opacity". No new rendering code is required for transparency; the target look is already achievable by flipping the two existing fields.

**Rationale**:
- `_rounded_subtitle_background_clip` (`video.py:1231`) draws an RGBA rounded rectangle with a configurable alpha; alpha 140 is already the designed semi-transparent value.
- The non-rounded "rect" branch (`video.py:1487-1517`) uses `alpha=255` (opaque) — that is why we must select the rounded branch, confirming the decision above.

**Alternatives considered**:
- Introduce a new `subtitle_background_opacity` config field: rejected — adds a user-facing knob the spec explicitly forbids (fixed style); alpha 140 already meets the target.

## Q4: Backward compatibility / other aspects

**Decision**: The override is scoped strictly to 9:16. For `landscape` (16:9) and `square` (1:1), `generate_video` leaves `params` untouched, so `config.toml` `[ui]` and task-request subtitle values continue to govern. This matches the clarification (FR-004) and keeps `test_subtitle_background_settings.py` expectations valid for non-9:16.

**Rationale**: Minimal blast radius; the fixed style never leaks into other aspect ratios.

## Open dependencies / assumptions carried into design

- Font glyph coverage: `resource/fonts/` already ships Farsi-capable fonts (Vazirmatn, R-3 card done). This feature does not change font *selection* logic beyond the existing `font_name` default; 9:16 override does not force a specific `font_name` (keeps whatever the caller set) to avoid breaking Fari/RTL rendering assumptions.
- `font_size` override uses `max(params.font_size, 80)` so it never *reduces* a caller that already requested a larger size.
- No encoding/FFmpeg changes (spec assumption confirmed by `generate_video` rendering subtitles via MoviePy text overlay before `_write_videofile_with_codec_fallback`).
