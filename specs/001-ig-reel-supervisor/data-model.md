# Data Model: IG Reel Agent — Daily Supervisor

**Source**: spec.md §Key Entities + plan/2026-09-29-ig-reel-agent/plan.md §data model
**Store**: `supervisor/store.py` — JSON files under `storage/`, created with
`mkdir -p` at startup; atomic write = temp + `os.replace()` (fsync, same dir);
per-store file lock (`fcntl.flock` POSIX / `msvcrt.locking` Windows).

---

## IdeaCard

**File**: `storage/idea_cards.json`

| Field | Type | Notes |
|-------|------|-------|
| `id` | 32-hex string | `sha1(f"{book}\|{claim}\|{quote}")[:32]`; deterministic; upsert key |
| `book` | str | Source book name |
| `claim` | str | Non-empty after trim |
| `quote` | str | Supporting quote; non-empty after trim |
| `example` | str | Concrete example; non-empty after trim |
| `lesson` | str | One-line actionable takeaway; dropped at ingest if empty/<`MIN_LESSON_LEN` |
| `type` | `principle`\|`tip`\|`insight` | Normalized; unknown → `principle` |
| `status` | `unused`\|`picked`\|`used`\|`needs_review` | Lifecycle below |
| `picked_date` | str (Tehran date) | Set when marked `picked` |
| `run_id` | str | The `DailyRun` that picked this card |

**State transitions**:

```
unused → picked   (08:00 daily job marks all 5 candidates)
picked → used     (only when reel reaches post_status=sent or operator acks manual post)
picked → unused   (reject / day-missed / TTS all-models-fail: all 5 candidates released)
```

---

## DailyRun

**File**: `storage/daily_runs.json` — one run per Tehran date (unique key)

| Field | Type | Notes |
|-------|------|-------|
| `run_id` | str | UUID |
| `date_tehran` | str | ISO date; unique per run |
| `candidate_card_ids` | list[str] (5) | Set at 08:00 pick |
| `picked_card_id` | str \| null | Set when operator picks or deadline fires |
| `picked_by` | `operator`\|`fallback` | How the pick was made |
| `hook_type` | str | Chosen by FR-4 rotation (not in last-7 window, not same as previous 2 days) |
| `script_status` | `pending`\|`approved`\|`rejected`\|`needs_review` | `approved` = validation passed, auto-proceed |
| `script_farsi` | str | TTS-ready normalized Farsi script (set when validation passes) |
| `caption` | str | 1-2 line Farsi caption (FR-10) |
| `hashtags` | list[str] | 3-5 Farsi-first hashtags (FR-10) |
| `narration_file` | str | Path to generated MP3 |
| `tts_model_used` | str \| null | The Gemini TTS model name that actually produced the narration (FR-005 audit) |
| `tts_models_tried` | list[str] | Ordered list of all models attempted in the chain walk (empty if primary succeeded) |
| `video_file` | str | Path to final MP4 |
| `post_status` | `not_scheduled`\|`scheduled`\|`posted`\|`failed`\|`manual` | |
| `scheduled_time_tehran` | str | 20:00 weekday / 14:00 Friday |
| `checkpoint` | `cards_picked`\|`script_approved`\|`video_built`\|`posting`\|`posted` | Granularity = per-stage enum; `resume` re-runs current stage |
| `retry_count` | int | Incremented on each FR-13 retry attempt |
| `last_error` | str \| null | Set on final stage failure |

---

## ClipUsageLog

**File**: `storage/clip_usage.json` — pruned rows > 30 days on every write

| Field | Type | Notes |
|-------|------|-------|
| `asset_id` | str | Pexels/Pixabay/Coverr asset id |
| `used_date` | str (Tehran date) | Day the clip was used |
| `run_id` | str | The DailyRun that used it |

Upsert is idempotent per usage event. 30-day window enables FR-8 deduplication.

---

## HookRotationLog

**File**: `storage/hook_rotation.json` — keep last 7 entries

| Field | Type | Notes |
|-------|------|-------|
| `date_tehran` | str | Day the hook was used |
| `hook_type` | str | e.g. `question`, `surprise`, `authority`, `list` |
| `opening_line` | str | First line of the script (supplies `recent_hooks` to FR-4) |

---

## MusicUsageLog

**File**: `storage/music_usage.json` — one row per day

| Field | Type | Notes |
|-------|------|-------|
| `track_id` | str | Pexels Audio track id or built-in pool filename |
| `used_date` | str (Tehran date) | Day the BGM was used |

Prevents same-track reuse on consecutive days (FR-7).

---

## IngestProgress

**File**: `storage/ingest_progress.json` — keyed by `book`

| Field | Type | Notes |
|-------|------|-------|
| `book` | str | Book name (upsert key) |
| `last_completed_chunk` | int | Last answered chunk index |
| `total_chunks` | int | Total chunks in the book file |
| `skipped_chunks` | list[int] | Chunk indices explicitly skipped via `--skip-chunk` |

A hard LLM `Error:` does NOT advance `last_completed_chunk`; re-run resumes at
`last_completed_chunk + 1`.
