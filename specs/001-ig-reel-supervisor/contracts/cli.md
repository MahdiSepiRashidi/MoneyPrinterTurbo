# Contracts: CLI Commands (supervisor/__main__.py)

All commands run via `python -m supervisor <command>` from the repo root
(or `uv run python -X utf8 -m supervisor ...` in dev). `[proxy]` honored for
all egress.

## `ingest-books <file>`

**Purpose**: One-time LLM pass over a plain-text book → idea cards (FR-1).

| Flag | Notes |
|------|-------|
| `--book NAME` | Book name used in the deterministic id key; default = filename stem |
| `--max-chunks N` | Cap LLM calls per run (quota control) |
| `--from-chunk N` | Force resume from chunk N |
| `--skip-chunk N[,N…]` | Mark chunk(s) content-refused, advance past with no LLM call |

Re-ingest without `--from-chunk` resumes at `last_completed_chunk + 1`
(idempotent upserts keep it safe); fully-ingested books are a no-op.

## `serve`

**Purpose**: Run the full supervisor as a long-lived process (FR-16).

Starts:
- The scheduler tick loop (08:00 pick; 18:00/12:00 deadlines; 19:55/13:55
  build + 20:00/14:00 post — R-4 our-side scheduling).
- The Telegram bot poll loop.
- On-start resume of any non-terminal `DailyRun` from `daily_runs.json`
  (NFR-8).

## `resume <run_id>`

**Purpose**: Continue a failed/stuck run from its last `checkpoint` (FR-13).
Re-runs the current stage (per-stage enum granularity, not a sub-step).

## POC / debug commands (ops, not part of the shipped pipeline)

| Command | Notes |
|---------|-------|
| `pexels-audio-poc` | Verify Pexels Audio endpoint + CC0 metadata (P-1) |
| `r10-check` | Non-destructive live check of the two execution paths (R-10) |
| `buffer-poc --list` | List Buffer org + channels to verify key + proxy (R-5) |
