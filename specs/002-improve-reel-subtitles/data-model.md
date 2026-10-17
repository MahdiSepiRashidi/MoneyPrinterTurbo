# Data Model: Improve Reel Subtitles for Instagram

**Feature**: `002-improve-reel-subtitles` | **Date**: 2026-10-16

This feature changes **runtime render-time fields** on existing models; it introduces no new persistence entities. The data model documents which fields are forced, under which condition, and the validation rules that bound them.

## Affected entities

### `VideoParams` (`app/models/schema.py`)

Subtitle-related fields involved in this feature (existing, not new):

| Field | Type | 9:16 forced value | Non-9:16 behavior |
|---|---|---|---|
| `subtitle_enabled` | `Optional[bool]` | `True` | unchanged (config / request) |
| `subtitle_position` | `Optional[str]` | `"custom"` | unchanged |
| `custom_position` | `float` | `67.0` | unchanged (default 70.0) |
| `text_fore_color` | `Optional[str]` | `"#FFFFFF"` | unchanged |
| `text_background_color` | `Union[bool, str]` | `"#000000"` | unchanged |
| `rounded_subtitle_background` | `bool` | `True` | unchanged |
| `subtitle_animation` | `SubtitleAnimation` | `"pop_spring"` | unchanged |
| `font_size` | `int` | `max(current, 80)` | unchanged |

**Validation / invariants**:
- The override applies **only** when `VideoAspect(video_aspect) == VideoAspect.portrait` ("9:16") **and** `subtitle_enabled` is requested. For all other aspect values the fields are left exactly as provided.
- `custom_position` must be a float in `[0, 100]` (existing `cli.py` validation: `custom_position` requires `subtitle_position == "custom"`).
- `font_size` is `int` ≥ 80 after the 9:16 override (never reduced below 80).
- `text_background_color` must be the string `"#000000"` (not the legacy `True`/`False` bool form) for the rounded semi-transparent branch to engage (`_rounded_subtitle_background_clip` expects a hex color, not a bool).

### `SubtitleRequest` (`app/models/schema.py`)

Mirrors `VideoParams` subtitle fields for the standalone subtitle-generation endpoint. **No schema change.** The fixed-style enforcement lives in the render layer (`generate_video`), which is shared; `SubtitleRequest` consumers that eventually call `generate_video` on a 9:16 output receive the same style automatically. If a future path renders `SubtitleRequest` without `generate_video`, the override helper `apply_instagram_subtitle_style` is the canonical call site to reuse.

## State / lifecycle

No new state machine. The subtitle fields are value objects mutated once (idempotently) at the start of `generate_video` for 9:16 reels, then read by `create_text_clip` per segment.

```
VideoParams constructed (any entry point)
        │
        ▼
generate_video(..., params)
        │
        ├─ aspect != 9:16  ────────────────► params unchanged
        │
        └─ aspect == 9:16 & subtitles on
                │
                ▼
        apply_instagram_subtitle_style(params)   # idempotent field assignment
                │
                ▼
        create_text_clip per SRT segment         # reads overridden fields
                │
                ▼
        MoviePy text overlay + encode (no FFmpeg change)
```

## Relationships

- `VideoParams` → used by `generate_video` (`app/services/video.py`) and `combine_videos`.
- `apply_instagram_subtitle_style(params)` → returns the same `params` object mutated in place (contract: idempotent, no allocation, no I/O).
- The override is orthogonal to BGM, materials, TTS stages; it only touches the subtitle/text-overlay stage.
