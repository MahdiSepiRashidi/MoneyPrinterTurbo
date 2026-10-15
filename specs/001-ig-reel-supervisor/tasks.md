# Tasks: IG Reel Agent — Daily Supervisor

**Input**: Design documents from `/specs/001-ig-reel-supervisor/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The feature spec and quickstart explicitly reference pytest test files; test tasks are included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- `supervisor/` — all new/updated supervisor code
- `test/supervisor/` — scoped tests (never the full MPT suite)
- `app/services/` — MPT read-only (reused, not modified)
- `resource/fonts/` — committed Farsi fonts
- `storage/` — runtime JSON stores

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify the existing project structure is ready for incremental work. No new project initialization needed — this is an existing repo.

- [ ] T001 Verify `supervisor/` module imports cleanly: run `uv run python -c "import supervisor"` from repo root; confirm no missing deps in `pyproject.toml`
- [ ] T002 [P] Verify Farsi fonts exist at `resource/fonts/Vazirmatn-Regular.ttf` and `resource/fonts/Vazirmatn-Bold.ttf`; add them if missing (R-3)
- [ ] T003 [P] Verify `config.toml` has `[supervisor]` section with `tts_voice`, `tts_model_fallbacks`, `buffer_api_key`, `telegram_bot_token` keys; copy from `config.example.toml` if needed

**Checkpoint**: Project boots; fonts present; config ready.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before any user story implementation.

- [X] T004 Verify `supervisor/store.py` JSON stores match `data-model.md` field definitions; add `tts_model_used` (str|null) and `tts_models_tried` (list[str]) fields to the `DailyRun` dataclass and `daily_runs.json` schema
- [X] T005 Verify `supervisor/config.py::load_supervisor_config()` exposes `tts_model_fallbacks` as an ordered list of model names (from `[supervisor] tts_model_fallbacks` config key); add the key to `config.example.toml` with the default chain `["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts", "gemini-3.8-flash-lite-tts"]`
- [X] T006 Verify `supervisor/flow.py::_tts_model_candidates()` and `_primary_tts_model()` work per the data model; confirm the primary model from `[app] gemini_tts_model_name` is prepended to the fallback list (no dedup loss)
- [X] T007 Implement TTS error classification in `supervisor/flow.py`: classify a `gemini_tts` call result (None + exception context) into `walkable` (429/503/transient) vs `terminal` (401/403/400/404); terminal errors MUST skip the remaining chain and raise `RuntimeError` with the specific reason; walkable errors advance to the next candidate
- [X] T008 Update `supervisor/flow.py` TTS stage (`make_tts_stage`) to record `run.tts_models_tried` and `run.tts_model_used` on success/failure; persist via `store.upsert_run(run)`

**Checkpoint**: Foundation ready — all user story implementation can now proceed.

---

## Phase 3: User Story 1 — Operator ingests a book into the idea-card pool (Priority: P1) 🎯 MVP

**Goal**: One-time LLM pass over a plain-text book produces atomic idea cards in the unused pool; re-ingest is idempotent.

**Independent Test**: `uv run python -m supervisor ingest-books test/resources/sample_book.txt --book sample` → cards appear in `storage/idea_cards.json`; re-run → zero new cards.

### Tests for User Story 1

- [X] T009 [P] [US1] Test idempotent ingest: `test/supervisor/test_ingest.py` — run ingest on same book twice, assert card count unchanged after second run
- [X] T010 [P] [US1] Test malformed LLM output rejection: `test/supervisor/test_ingest.py` — mock LLM returning garbage, assert no cards persisted, warning logged

### Implementation for User Story 1

- [X] T011 [P] [US1] Implement chunked LLM ingest with auto-resume in `supervisor/ingest.py` (FR-001): read book file, split into chunks, call `supervisor/llm.py::complete()`, parse cards, upsert to `IdeaCardStore`
- [X] T012 [US1] Implement `IngestProgress` store in `supervisor/store.py`: `last_completed_chunk`, `total_chunks`, `skipped_chunks` per book; hard LLM error does NOT advance progress
- [X] T013 [US1] Implement `--from-chunk N` and `--skip-chunk N` CLI flags in `supervisor/__main__.py` for the `ingest-books` subcommand (contracts/cli.md)
- [X] T014 [US1] Wire `--max-chunks N` flag to cap LLM calls per run (quota control); combine with auto-resume

**Checkpoint**: `ingest-books` command works end-to-end; cards land in the unused pool; re-ingest is a no-op.

---

## Phase 4: User Story 2 — Operator picks today's card at 08:00 Tehran (Priority: P2)

**Goal**: Daily 08:00 job sends 5 unused cards to the operator over Telegram; operator replies 1-5 to lock; deadline fallback picks randomly.

**Independent Test**: Trigger the 08:00 job with 5+ unused cards; confirm 5 numbered cards arrive in Telegram; reply `3`; confirm `picked_card_id` set and `picked_by: operator` recorded.

### Tests for User Story 2

- [X] T015 [P] [US2] Test 08:00 candidate selection: `test/supervisor/test_daily.py` — mock 7 unused cards, assert exactly 5 sent, all marked `picked` with run_id
- [X] T016 [P] [US2] Test deadline fallback: `test/supervisor/test_daily.py` — no operator reply by deadline, assert random pick + `picked_by: fallback`
- [X] T017 [P] [US2] Test fewer-than-5 cards: `test/supervisor/test_daily.py` — only 3 unused cards, assert 3 sent with "ingest more" warning

### Implementation for User Story 2

- [X] T018 [US2] Implement 08:00 Tehran scheduling tick in `supervisor/daily.py` (FR-002/FR-003): select 5 unused `IdeaCard`s, mark all `picked` with the day's `run_id`, send numbered list via `supervisor/telegram_client.py`
- [X] T019 [US2] Implement operator pick handling in `supervisor/telegram_client.py`: parse reply `1`–`5` from the candidate message context, set `DailyRun.picked_card_id` + `picked_by: operator`, advance checkpoint to `cards_picked`
- [X] T020 [US2] Implement deadline fallback in `supervisor/daily.py`: at 18:00 (weekday) / 12:00 (Friday) Tehran, if `picked_by` is still unset, pick randomly from the 5 candidates, set `picked_by: fallback`, proceed to script stage

**Checkpoint**: 08:00 pick cycle works; operator can lock a card; deadline fallback auto-proceeds.

---

## Phase 5: User Story 3 — Farsi script generated and auto-validated before video build (Priority: P3)

**Goal**: Generate a 150-220 word TTS-ready Farsi script; auto-validate; on pass → media pipeline proceeds; on fail → operator notified with `retry`/`miss-day`.

**Independent Test**: Provide a valid idea card, trigger script generation; passing script auto-starts media stages; failing script triggers Telegram notification with `retry`/`miss-day` options.

### Tests for User Story 3

- [X] T021 [P] [US3] Test script generation word count: `test/supervisor/test_flow_us3.py` — assert 150–220 words, correct ZWNJ/harakat via `farsi_norm.validate()`
- [X] T022 [P] [US3] Test hook rotation: `test/supervisor/test_flow_us3.py` — assert hook type not in last-7-day `HookRotationLog`
- [X] T023 [P] [US3] Test auto-proceed on validation pass: `test/supervisor/test_flow_us3.py` — script passes `farsi_norm.validate()`, assert media stages begin without operator input
- [X] T024 [P] [US3] Test validation-failure notification: `test/supervisor/test_flow_us3.py` — script fails, assert operator receives reason + `retry`/`miss-day` options via Telegram
- [X] T025 [P] [US3] Test deadline auto-retry: `test/supervisor/test_flow_us3.py` — all out-of-range, assert one auto-regen; gate re-entered (checkpoint reset)

### Implementation for User Story 3

- [X] T026 [US3] Implement script generation in `supervisor/scriptgen.py` (FR-004): call `supervisor/llm.py::complete()` with the picked card + rotating hook type; produce 150–220 word Farsi script; store on `DailyRun.script_farsi`
- [X] T027 [US3] Implement TTS-ready normalization + validation gate in `supervisor/farsi_norm.py` (FR-005): `normalize()` joins ZWNJ, inserts harakat, clamps punctuation; `validate()` returns a list of issues (empty = pass)
- [X] T028 [US3] Implement auto-proceed on validation pass in `supervisor/flow.py`: when `farsi_norm.validate()` returns `[]`, advance checkpoint to `script_approved` and trigger the TTS stage automatically (no operator approval step)
- [X] T029 [US3] Implement validation-failure notification + `retry`/`miss-day` handling in `supervisor/approval.py` (rework FR-005): send specific failure reason to operator; `retry` regenerates + re-validates; `miss-day` releases all 5 candidates to `unused`, records day-missed alert, no reel built
- [X] T030 [US3] Implement deadline auto-retry in `supervisor/flow.py`: if no operator reply by deadline, auto-regenerate once; second failure → day-missed path (same as `miss-day`)
- [X] T031 [US3] Implement hook rotation in `supervisor/scriptgen.py`: read `HookRotationLog` (last 7 days), select a type not in that window and not the same as the previous 2 days; log the chosen hook on success

**Checkpoint**: Script generation + auto-validation gate works end-to-end; passing scripts auto-advance to media; failing scripts notify the operator.

---

## Phase 6: User Story 4 — Final reel assembled and posted to Instagram (Priority: P4)

**Goal**: Generate TTS narration (with Gemini model fallback chain), BGM, select clips, encode the reel, and post via Buffer.

**Independent Test**: With a valid `DailyRun` whose script passed validation, run media + post stages; confirm ≤48 MB 9:16 MP4, Buffer post reaches `sent`, picked card → `used`.

### Tests for User Story 4

- [X] T032 [P] [US4] Test TTS model fallback chain: `test/supervisor/test_flow_us4.py` — mock primary model returning 429, second model returning audio; assert `tts_model_used` = second model, `tts_models_tried` = [primary, second]
- [X] T033 [P] [US4] Test TTS terminal error (401): `test/supervisor/test_flow_us4.py` — mock 401 on primary; assert chain is NOT walked, `RuntimeError` raised with 401 reason, day-missed path triggered
- [X] T034 [P] [US4] Test TTS all-models-fail: `test/supervisor/test_flow_us4.py` — mock all 4 models returning 429; assert `last_error` set after 3 full chain walks, day-missed alert
- [X] T035 [P] [US4] Test BGM no-reuse: `test/supervisor/test_flow_us4.py` — assert today's track ≠ yesterday's from `MusicUsageLog`
- [X] T036 [P] [US4] Test clip 30-day dedup: `test/supervisor/test_flow_us4.py` — insert a clip used 29 days ago, assert it is excluded; insert one used 31 days ago, assert it is included
- [X] T037 [P] [US4] Test Buffer post success: `test/supervisor/test_flow_us4.py` — mock `BufferClient.create_post` + `find_post` reaching `status: sent`; assert `post_status: posted`, picked card → `used`
- [X] T038 [P] [US4] Test Buffer post failure → manual fallback: `test/supervisor/test_flow_us4.py` — mock 3 failed attempts; assert video + caption sent to Telegram, `post_status: manual`

### Implementation for User Story 4

- [X] T039 [US4] Implement TTS stage with Gemini model fallback chain in `supervisor/flow.py` (FR-006): `make_tts_stage()` walks `_tts_model_candidates(cfg)` (primary + `tts_model_fallbacks`); single call per model (no per-model retries); walkable errors (429/503/transient) advance to next model; terminal errors (401/403/400/404) skip remaining chain and raise immediately; record `tts_model_used` / `tts_models_tried` on `DailyRun`
- [X] T040 [US4] Implement FR-013 chain-walk timing in `supervisor/flow.py`: the whole chain walk is one FR-013 attempt; 3 backoff delays (30s/120s/600s) apply between full chain walks, not between individual models
- [X] T041 [P] [US4] Implement BGM fetch with no-reuse in `supervisor/bgm_pexels.py` (FR-007): query Pexels Audio API for CC0 tracks, check `MusicUsageLog` for yesterday's track, exclude it; if API unavailable, fall back to built-in pool in `resource/bgm/`
- [X] T042 [P] [US4] Implement clip selection with 30-day dedup in `supervisor/clip_rank.py` (FR-008): rank clips by semantic fit (LLM score), exclude any `asset_id` in `ClipUsageLog` within last 30 days, suppress clips with download count above configured threshold
- [X] T043 [US4] Implement final reel encode in `supervisor/flow.py` (FR-009): call MPT's `generate_final_videos` with 1080x1920, 60-90s, ≤48 MB, Farsi subtitles burned with Vazirmatn font, configured CRF + bitrate cap
- [X] T044 [P] [US4] Implement caption + hashtag generation in `supervisor/scriptgen.py` (FR-010): 1-2 line Farsi caption (not verbatim narration repeat), exactly one follow+bio CTA, 3-5 Farsi-first hashtags; store on `DailyRun`
- [X] T045 [US4] Implement Buffer post stage in `supervisor/flow.py` (FR-011): upload MP4 to `media_host.py` → public URL; call `BufferClient.create_post` with reel metadata; poll `find_post` until `status: sent`; on success advance checkpoint to `posted`, mark picked card `used`
- [X] T046 [US4] Implement manual post fallback in `supervisor/flow.py` (FR-012): after 3 failed Buffer attempts, send video file + caption to operator via Telegram; record `post_status: manual`; operator confirms via `ack-post` command
- [X] T047 [US4] Implement `media_host.py` (R-9): `upload_mp4(path) → public_url` using Cloudinary (default, `[supervisor] buffer_media_host = "cloudinary"`) or Cloudflare R2; URL must be non-expiring and bot-unblocked
- [X] T048 [US4] Implement day-missed alert in `supervisor/flow.py`: if TTS all-models-fail or post failure occurs after the post time (20:00/14:00 Tehran), send Telegram alert with reason + confirmation no reel posted; release all 5 candidates to `unused`

**Checkpoint**: Full media + post pipeline works end-to-end; TTS fallback chain is Gemini-only; Buffer post or manual fallback completes the day.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories.

- [X] T049 [P] Run `graphify update .` after each completed task batch (Constitution Principle IV)
- [X] T050 [P] Implement `supervisor/__main__.py` CLI: `serve` (scheduler + Telegram bot + on-start resume), `resume <run_id>` (FR-014), `ingest-books` flags (contracts/cli.md)
- [X] T051 [P] Implement FR-014 `resume <run_id>` in `supervisor/flow.py`: load `DailyRun` from `daily_runs.json`, re-run the stage owning the current checkpoint
- [X] T052 [P] Implement FR-016 Docker packaging: single image with pipeline + scheduler + Telegram bot; `TZ=Asia/Tehran`; on-start resume of non-terminal runs
- [X] T053 [P] Verify `test/supervisor/test_daily_flow.py` end-to-end pipeline test passes: ingest → pick → script → TTS (with fallback) → BGM → clips → encode → Buffer → `used`/`unused` transitions
- [X] T054 [P] Run quickstart.md validation scenarios (sections 1-8) as a final integration check

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Stories (Phases 3-6)**: All depend on Foundational phase completion
  - US1 (P1): No dependency on other stories
  - US2 (P2): No dependency on other stories (reads `IdeaCardStore` populated by US1)
  - US3 (P3): Depends on US2 (needs `picked_card_id` on the `DailyRun`)
  - US4 (P4): Depends on US3 (needs `script_farsi` on the `DailyRun`)
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **US1 (P1)**: Can start after Foundational — independent
- **US2 (P2)**: Can start after Foundational — reads the card pool US1 populates, but is independently testable with a seeded store
- **US3 (P3)**: Depends on US2's `picked_card_id`; can be tested independently with a pre-set `DailyRun`
- **US4 (P4)**: Depends on US3's `script_farsi`; can be tested independently with a pre-set validated script

### Within Each User Story

- Tests MUST be written and confirm they FAIL before implementation
- Models/store changes before services
- Services before integration wiring
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel
- Within each story, [P]-marked tests can run in parallel
- US1 and US2 can proceed in parallel after Foundational (different files: `ingest.py` vs `daily.py`/`telegram_client.py`)
- US4 sub-tasks T041 and T042 are independent (BGM vs clips) and can run in parallel
- US4 sub-tasks T032-T038 (tests) can all run in parallel

---

## Parallel Example: User Story 4

```bash
# Launch all TTS fallback tests together:
Task: "Test TTS model fallback chain: test/supervisor/test_flow.py"
Task: "Test TTS terminal error (401): test/supervisor/test_flow.py"
Task: "Test TTS all-models-fail: test/supervisor/test_flow.py"

# Launch independent media sub-tasks together:
Task: "Implement BGM fetch: supervisor/bgm_pexels.py"
Task: "Implement clip selection: supervisor/clip_rank.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 (ingest)
4. **STOP and VALIDATE**: Run `ingest-books` on a sample book; confirm cards + idempotency
5. The idea-card pool is now populated — the daily pipeline has content to work with

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (ingest) → Test independently → cards in pool (MVP!)
3. Add User Story 2 (pick) → Test independently → operator can pick a card
4. Add User Story 3 (script) → Test independently → script + validation gate works
5. Add User Story 4 (reel + post) → Test independently → full pipeline to Buffer
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:
1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: US1 (ingest) + US2 (pick) — independent files
   - Developer B: US3 (script + validation) — depends on US2 output
   - Developer C: US4 (TTS fallback + media + Buffer) — depends on US3 output
3. Stories integrate at checkpoint boundaries; US4 can be built against a pre-seeded `DailyRun` with `script_farsi` already set

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- TTS fallback is Gemini-only (no Edge-TTS); error classification per FR-006 clarification
- Constitution Principle I: run only `test/supervisor/*` tests, never the full MPT suite
- Constitution Principle IV: run `graphify update .` after code changes

---

## Phase 8: Convergence

**Purpose**: Close the gap between the spec/plan and the current code. The green
`test/supervisor/` suite (264 tests) encodes the superseded approve/rewrite/reject +
`review` design; it is not evidence that FR-005's auto-validate + retry/miss-day design
is met. Each task below traces to a Convergence finding (F-number in parentheses).

- [X] T055 **CRITICAL** Rebuild `supervisor/approval.py` to the FR-005 auto-validate + `retry`/`miss-day` design, removing the operator `approve`/`review` gate; wire `scriptgen.apply_to_run` so a validation pass (`farsi_norm.validate()` empty) auto-advances the checkpoint and triggers the media pipeline with no operator input (contradicts, F1)
- [X] T056 Implement FR-005 validation-failure handling: on a failing script, notify the operator via Telegram with the specific failure reason and offer `retry` (regenerate + re-validate) and `miss-day` (skip the reel, record day-missed alert, release all 5 candidates to `unused`); on no reply by the deadline, auto-retry generation once and if it fails, miss the day (missing, F2)
- [X] T057 Implement FR-011 `find_post`→`sent` confirmation loop in `supervisor/flow.py::make_post_stage`: poll `BufferClient.find_post` until `status:"sent"` before setting `post_status:"posted"` and marking the picked card `used`; on `status:"error"` set `post_status:"failed"` + Telegram alert — do NOT mark the card `used` on `create_post` success (missing, F5)
- [X] T058 Implement FR-012 manual fallback in `supervisor/flow.py`: after the 3 failed Buffer attempts, send the video file + caption to the operator via Telegram, record `post_status:"manual"`, and add the `ack-post` command that marks the picked card `used` (missing, F6)
- [X] T059 Implement `supervisor/media_host.py` (R-9): `host_video(path, cfg) -> public_url` using Cloudinary (default, `[supervisor] buffer_media_host = "cloudinary"`) or Cloudflare R2; URL must be non-expiring and bot-unblocked, and wire it as the real source for `flow._resolve_media_url` (missing, F4)
- [X] T060 Add `test/supervisor/test_daily_flow.py`: fully-mocked end-to-end pipeline test (ingest → pick → script+validate → TTS with fallback → BGM → clips → encode → Buffer → card `used`/`unused` transitions); re-mark T053 with passing evidence (missing, F3)
- [X] T061 Make FR-014 `resume <run_id>` continue any non-terminal run across all stages including the script/validation stage (currently only the registered media stages are re-driven), so a run stuck at `cards_picked`/`script` is resumable end-to-end (partial, F7)
- [X] T062 Review/justify or relocate the four ad-hoc live-run scripts `supervisor/fr6_check.py`, `supervisor/fr6_fallback_check.py`, `supervisor/fr6_full.py`, `supervisor/fr8_full.py`, `supervisor/fr8_retry.py` (not in the plan module list); keep `r10_check`/`buffer_poc`/`bgm_poc` (justified by quickstart §7–§8 + POC contract) (unrequested, F8)
- [X] T063 Satisfy FR-016 Docker packaging: add a supervisor entrypoint (`python -m supervisor serve`) to the image (or a dedicated image) with `TZ=Asia/Tehran` and on-start resume of non-terminal runs — the current Dockerfile only runs the Streamlit webui (partial, F9)
- [X] T064 Document the missing `[supervisor]` keys in `config.example.toml`: `enabled`, `candidates_count`, `candidates_llm_ranking`, `pick_deadline_weekday/friday`, `post_time_weekday/friday`, `clip_source`, `clip_max_downloads`, `bgm_moods`, `bgm_volume` (partial, F10)
- [X] T065 Run `graphify update .` and the scoped `test/supervisor/` files covering T055-T060, and note Trello card precedence for the FR-5/FR-15 approval-flow discrepancy per Constitution Principle II (Constitution IV)

**Completed 2026-10-15 (implementation):** Phase 8 landed against the spec/plan's
FR-005 auto-validate design. `supervisor/approval.py` now exposes `retry` /
`miss_day` / `ack_post` (the `approve`/`rewrite`/`reject` + `review` commands are
removed); `flow.make_script_stage` auto-advances the gate on a passing script and
re-enters it on failure; `flow.make_post_stage` runs the FR-011 `find_post`→`sent`
loop and the FR-012 manual fallback (raising `PostManualFallbackPending` so a manual
run stays non-terminal until `ack-post`); `media_host.py` provides the R-9 public URL
seam; `__main__.py` ships the `retry`/`miss-day`/`ack-post` CLI + on-start resume;
`daily.py` adds the FR-005 deadline auto-retry job; `Dockerfile.supervisor` is the
FR-016 supervisor image (`TZ=Asia/Tehran`); `config.example.toml` documents the
remaining `[supervisor]` keys. `test/supervisor/test_daily_flow.py` (T053 E2E) added;
`test_flow.py` / `test_flow_us3.py` / `test_flow_us4.py` / `test_scriptgen.py` /
`test_bgm_pexels.py` updated to the new design. Scoped suite: 278 passed.

**Trello discrepancy (Constitution II):** the Trello card **FR-5 "Script approval gate"**
(and FR-4 / FR-15 / FR-6 sub-steps) still describe the old `approve`/`rewrite`/`reject` +
`review <text>` flow. The spec's 2026-10-11 clarifications + `plan.md` supersede that with
auto-validate + `retry`/`miss-day` (no operator approval step). This implementation follows
the spec/plan (the most recent intent). Per the card-precedence rule the **FR-5 card must be
reconciled** (update its "Done when" to the retry/miss-day behavior and remove `review <text>`
from FR-15); until reconciled, the discrepancy is recorded here and the card remains the
open governance item.
