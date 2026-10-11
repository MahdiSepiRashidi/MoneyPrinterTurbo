# Quickstart: Validate the IG Reel Supervisor End-to-End

A runnable, low-risk validation path that proves the pipeline works. Each step
is non-destructive or fully offline (stubs/mocks) unless marked **LIVE**.

See [data-model.md](./data-model.md) for entity/field details and
[contracts/](./contracts/) for the exact command + API shapes.

## Prerequisites

- Python 3.11+ with MPT deps installed (`uv sync`).
- FFmpeg on PATH (MPT's `get_ffmpeg_binary` resolves it).
- `resource/fonts/Vazirmatn-Regular.ttf` + `Vazirmatn-Bold.ttf` present (R-3).
- Local `config.toml` with `[supervisor]` + `[app]` LLM + `[proxy]` keys
  (copy from `config.example.toml`; fill keys).

## 1. Ingest a book (offline-OK with a stub LLM)

```bash
uv run python -X utf8 -m supervisor ingest-books test/resources/sample_book.txt --book sample
```

**Expect**: `storage/idea_cards.json` gains cards, each with non-empty
`claim`/`quote`/`example`/`lesson`. Re-run the same file → **zero new cards**
(idempotency, R-11).

## 2. Store invariants

```bash
uv run python -X utf8 -m pytest -q test/supervisor/test_store.py
```

**Expect**: upsert idempotency, 30-day clip prune, atomic write (no `.tmp`
leftover, corrupt-JSON self-heal), and 4-process concurrent upsert all green.

## 3. Farsi normalization + validator

```bash
uv run python -X utf8 -m pytest -q test/supervisor/test_farsi_norm.py
```

**Expect**: `normalize()` → TTS-ready text; `validate()` → `[]` for correct
corpus, non-empty flags for broken samples in `test/resources/farsi/`.

## 4. Script generation + auto-validation gate

```bash
uv run python -X utf8 -m pytest -q test/supervisor/test_scriptgen.py test/supervisor/test_flow.py
```

**Expect**: a 150–220-word TTS-ready Farsi script; passing validation auto-
continues (no approval step); a failing script routes to the `retry`/`miss-day`
path (FR-005).

## 5. Retry / backoff / resume engine

```bash
uv run python -X utf8 -m pytest -q test/supervisor/test_flow.py
```

**Expect**: 3-attempt backoff (30/120/600 s), one fallback-provider attempt,
checkpoint advances only on success, `resume <run_id>` continues at the right
stage, day-missed alert fires only after the post time. TTS stage: whole Gemini
model chain walk is one FR-013 attempt (single call per model, backoff between
full walks); 401/403/400/404 skip the chain → terminal day-missed.

## 6. End-to-end daily flow (fully mocked)

```bash
uv run python -X utf8 -m pytest -q test/supervisor/test_daily_flow.py
```

**Expect**: ingest → 08:00 pick → script + validate → media stages → Buffer post
all driven with module-level callables patched; final MP4 9:16 and ≤48 MB;
`DailyRun.checkpoint`/`post_status` correct at each stage; picked card → `used`,
4 candidates → `unused`; `clip_usage.json` 30-day dedup + `music_usage.json`
no-reuse assertions pass.

## 7. **LIVE** media chain smoke (needs keys + proxy)

```bash
uv run python -X utf8 -m supervisor.r10_check
```

**Expect**: real `generate_audio` (Gemini TTS `gemini:Charon`) →
`generate_subtitle` → `get_video_materials` (`video_source="local"`) →
`generate_final_videos` produces a 9:16 `final-1.mp4` (~1 MB, ≤48 MB) under a
synthetic `task_id` with no task-manager conflict.

## 8. **LIVE** Buffer Reel POC (needs Buffer key + proxy)

```bash
uv run python -X utf8 -m supervisor.buffer_poc --list
```

**Expect**: authenticated against the operator's Buffer account; lists org +
the connected Instagram channel. A `createPost` + `find_post` reaching
`status: "sent"` confirms the reel path (verified 2026-10-01).

## After any code change

```bash
graphify update .
```

Refreshes the knowledge graph (constitution Principle IV). Run only the
`test/supervisor/` files that cover your change — never the full suite
(constitution Principle I).
