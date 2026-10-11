# Implementation Plan: IG Reel Agent — Daily Supervisor

**Branch**: `[001-ig-reel-supervisor]` | **Date**: 2026-10-07 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-ig-reel-supervisor/spec.md`

## Summary

Add a daily automated reel-supervisor pipeline to MoneyPrinterTurbo: ingest books into
an idea-card pool, generate a TTS-ready Farsi script on a schedule, assemble a 9:16 reel,
and post it to Instagram via Buffer — with the operator steering every decision through a
Telegram bot. All pipeline stages run in-process and are driven by MPT's existing media
functions plus new supervisor-owned LLM/text stages.

## Technical Context

**Language/Version**: Python 3.11+ (MPT minimum; supervisor code must stay 3.11-compatible).

**Primary Dependencies**:
- MPT's existing LLM/media services (`app.services.llm`, `app.services.voice`,
  `app.services.video`, `app.services.material`, `app.services.bgm`).
- `supervisor/llm.py` — the raw/un-scrubbed text-LLM client (wraps
  `app.services.llm._generate_response`, no scrubbing).
- `requests` + `pysocks` — for Buffer/Telegram egress through the `[proxy]` SOCKS5 relay.
- `moviepy` 2.2.1 — final reel encode (via MPT's `generate_final_videos`).
- `zoneinfo` — Tehran-timezone scheduling (no APScheduler/cron).

**Storage**: JSON files under `storage/` (see data-model.md): `idea_cards.json`,
`daily_runs.json`, `clip_usage.json`, `hook_rotation.json`, `music_usage.json`,
`media_host` temp dir. All writes are atomic (temp + `os.replace` + fsync) and
flock-locked per store.

**Testing**: pytest, scoped to `test/supervisor/` (never the full suite, per
constitution Principle I). Farsi fixture corpus in `test/resources/farsi/`.

**Target Platform**: CPU-only Linux server (production) and Docker Desktop on
Windows (dev). No GPU workloads.

**Project Type**: CLI/scheduler service (sub-module of the MPT repo, no standalone
distribution; runs via `python -m supervisor`).

**Performance Goals**:
- One reel per day; pipeline latency budget is one 20:00 Tehran post per day.
- TTS narration must fit 60–90 s for a 150–220-word script.
- Final MP4 ≤ 48 MB (Buffer's upload cap), ≤ 4.5 Mbps max bitrate.

**Constraints**:
- All external egress (Buffer, Telegram, LLM providers not directly reachable) goes
  through `[proxy]` (SOCKS5).
- No Meta developer account; Buffer middleware owns the IG posting credentials.
- LLM provider switch is config-only (FR-14); Gemini free tier = 10 TTS req/day.
- TTS fallback is Gemini-model-chain-only (FR-6): no Edge-TTS or other non-Gemini
  provider is ever a TTS fallback; the ordered `[supervisor] tts_model_fallbacks`
  chain is walked on a 429/503/transient failure. Error classification: 429/503/
  transient-network advance to the next model; 401/403/400/404 are terminal (skip
  the chain, go straight to day-missed with the specific error reason). Chain-walk
  timing: single call per model (no per-model retries); the whole chain walk is one
  FR-013 attempt (3 backoff delays 30s/120s/600s between full walks). Only
  all-models-fail triggers the day-missed path.
- Farsi fonts: Vazirmatn TTFs committed to `resource/fonts/` (R-3).

**Scale/Scope**: Single operator, one Telegram chat, ≤ 5 cards sent per day,
≤ 30-day clip dedup window, ≤ 7-day hook rotation window. No multi-user, no
high-throughput requirements.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status |
|-----------|-------------|--------|
| I. Test-Scoped Execution | Only run `test/supervisor/*`; never the full suite as part of a feature task. | Pass — plan scopes all tests to `test/supervisor/`. |
| II. Trello-First Task Workflow | Locate Trello card before task work; card takes precedence over plan. | Pass — plan notes card precedence; implementation tasks must check Trello first. |
| III. LLM Provider Abstraction | All LLM calls go through `LLMProviderSpec` / registered providers. | Pass — supervisor/llm.py already wraps the registered-provider path. |
| IV. Video Pipeline Integrity | Each stage independently testable; `graphify update .` after code changes. | Pass — flow.py stage wrappers enforce per-stage testability. |
| V. Observability & Error Propagation | Structured logging for external-service stages; no silent exception swallowing. | Pass — flow.py retries log stage context; errors surface with `last_error` on DailyRun. |
| Python 3.11+ | No 3.12+ features. | Pass. |
| FFmpeg via `get_ffmpeg_binary` | No hardcoded ffmpeg paths. | Pass — MPT's video service already enforces this. |
| API keys from config | No hardcoded keys in source. | Pass — all keys read from `config.toml`. |
| graphify update after code changes | Run `graphify update .` after each commit. | Pass — noted in Development Workflow. |

**Gate result: PASS.** No violations to justify.

## Project Structure

### Documentation (this feature)

```text
specs/001-ig-reel-supervisor/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
supervisor/
├── __main__.py         # CLI entry: ingest-books, serve, resume
├── config.py           # [supervisor] config + now_tehran()          [EXISTS]
├── llm.py              # Text-LLM client (raw, un-scrubbed; fallback) [EXISTS]
├── store.py            # JSON stores: IdeaCard, DailyRun, etc.       [EXISTS]
├── ingest.py           # FR-1: book → idea cards                     [EXISTS]
├── daily.py            # FR-2/FR-3: 08:00 pick + deadline fallback    [EXISTS]
├── scheduler.py        # In-process 30s tick loop                      [EXISTS]
├── scriptgen.py        # FR-4/FR-10: Farsi script + caption + tags    [EXISTS]
├── farsi_norm.py       # FR-17: TTS-ready normalization + validator   [EXISTS]
├── flow.py             # FR-13: stage retry/backoff + checkpoint      [EXISTS]
├── buffer.py           # FR-11: Buffer GraphQL client (reel post)     [EXISTS]
├── media_host.py       # R-9: public MP4 URL provider (Cloudinary/R2) [BUILD]
├── bgm_pexels.py       # FR-7: daily BGM from Pexels Audio API        [EXISTS]
├── clip_rank.py        # FR-8: semantic clip selection + dedup        [EXISTS]
├── telegram_client.py # FR-15: Telegram bot (sole operator surface)   [EXISTS]
└── approval.py         # FR-5: validation gate + retry/miss-day       [UPDATE]

app/services/
├── llm.py              # MPT LLM service (raw _generate_response used by supervisor)
├── voice.py            # TTS dispatch (pluggable provider)
├── video.py            # FFmpeg encode (generate_final_videos)
├── material.py         # Stock footage search (Pexels/Pixabay/Coverr)
└── bgm.py              # BGM file resolution

resource/fonts/
├── Vazirmatn-Regular.ttf
└── Vazirmatn-Bold.ttf

test/supervisor/
├── test_ingest.py
├── test_daily.py
├── test_flow.py
├── test_scriptgen.py
├── test_farsi_norm.py
├── test_bgm_pexels.py
├── test_clip_rank.py
├── test_store.py
├── test_llm.py
└── test_daily_flow.py # F-1: end-to-end pipeline test

storage/                # created at runtime; JSON stores
```

**Structure Decision**: Single project — the supervisor is a sub-module of
MoneyPrinterTurbo, not a standalone package. All new code lives in `supervisor/`;
MPT's `app/services/` is reused read-only. Tests live in `test/supervisor/`.

**Build status** (as of 2026-10-07): Most modules already exist and are tested
(exists = implemented + green in `test/supervisor/`). Remaining work:

| Module | Status | Notes |
|--------|--------|-------|
| `media_host.py` | BUILD | R-9 public MP4 URL provider (Cloudinary default / R2 alt). Buffer has no upload endpoint; needs a stable, non-expiring, bot-unblocked URL. |
| `approval.py` | UPDATE | Currently the old approve/rewrite/reject gate. Must be reworked to the auto-validate + `retry`/`miss-day` design (FR-005) and wired so passing validation auto-continues the media pipeline. |
| FR-11 wiring | UPDATE | `buffer.py` exists (client + POC verified); wire `media_host.py` + flow + tests per the FR-11 card. |

> **Spec/Trello discrepancy (constitution Principle II):** `approval.py` and Trello
> card FR-5 still describe the old approve/rewrite/reject flow, and FR-15 lists a
> `review <text>` command. The spec now mandates auto-validation with `retry`/`miss-day`
> (no approval step). Per the card-precedence rule, reconcile the Trello FR-5/FR-15
> cards with this design before implementation; until then the discrepancy is noted here.

## Complexity Tracking

> No violations to justify — Constitution Check passed on all gates.
