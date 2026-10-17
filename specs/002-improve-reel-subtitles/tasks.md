# Tasks: Improve Reel Subtitles for Instagram

**Input**: Design documents from `/specs/002-improve-reel-subtitles/`

**Prerequisites**: plan.md ✓, spec.md ✓, research.md ✓, data-model.md ✓, contracts/ ✓

**Tests**: Explicitly requested in plan.md project structure (`test_instagram_subtitle_style.py`). Test tasks are included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `app/`, `test/` at repository root
- Paths shown below follow the existing project structure

<!--
  Phase order:
  Phase 1: Setup — confirm baseline test suite passes
  Phase 2: Foundational — add `apply_instagram_subtitle_style` helper in video.py (blocking prerequisite for all stories)
  Phase 3: US1 (P1) — 9:16 readable subtitle position + size
  Phase 4: US2 (P2) — fixed style enforcement on 9:16 (color, background, animation)
  Phase 5: US3 (P2) — cross-background readability validation
  Phase 6: Polish — config.toml docs, regression test pass, graphify update
-->

---

## Phase 1: Setup

**Purpose**: Confirm the existing subtitle render tests pass on the current branch, establishing a green baseline before any code changes.

- [X] T001 Run `python -m unittest test.services.test_subtitle_background_settings -v` from repo root and confirm all existing tests pass; record result
- [X] T002 [P] Confirm `app/services/video.py` lines 1397–1565 (`create_text_clip`) render correctly in a 9:16 test reel by running the existing subtitle tests without changes; confirm `generate_video` is the single render entry used by the task pipeline, API, and CLI

**Checkpoint**: Baseline green — existing subtitle tests pass unchanged.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Add the module-level helper that all user stories depend on. No user story can be implemented without this.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T003 [US1] Add `apply_instagram_subtitle_style(params: VideoParams) -> VideoParams` function at module level in `app/services/video.py` (place directly above `generate_video`). The function MUST:
  - Set `params.subtitle_enabled = True`
  - Set `params.subtitle_position = "custom"`
  - Set `params.custom_position = 67.0`
  - Set `params.text_fore_color = "#FFFFFF"`
  - Set `params.text_background_color = "#000000"` (string, not bool)
  - Set `params.rounded_subtitle_background = True`
  - Set `params.subtitle_animation = "pop_spring"`
  - Set `params.font_size = max(params.font_size, 80)`
  - Add a `logger.info("applying fixed Instagram subtitle style for 9:16 reel")` line
  - Return `params` (same object, mutated in place, idempotent)
- [X] T004 [US1] In `app/services/video.py`, inside `generate_video(...)`, call `apply_instagram_subtitle_style(params)` at the top of the function **only** when `VideoAspect(params.video_aspect) == VideoAspect.portrait` (i.e., `params.video_aspect == "9:16"`) **and** `params.subtitle_enabled` is truthy; do **not** call it for any other aspect ratio
- [X] T005 [P] [US1] Create `test/services/test_instagram_subtitle_style.py` with a `TestInstagramSubtitleStyle` class containing one test: call `apply_instagram_subtitle_style` on a fresh `VideoParams(video_subject="test", video_aspect="9:16")` and assert every field in the C-2 contract is set correctly (position, custom_position, colors, rounded, animation, font_size); also assert that calling it twice is idempotent

**Checkpoint**: Foundation ready — helper exists, is called correctly in `generate_video`, and unit test T005 passes.

---

## Phase 3: User Story 1 — Readable 9:16 Subtitles (Priority: P1) 🎯 MVP

**Goal**: 9:16 reels generated with the default config produce subtitles at ≈67% down the frame (≈33% up from bottom) with font size ≥ 80px, white on semi-transparent black rounded background.

**Independent Test**: Run `python cli.py --video-aspect 9:16 --subtitle-enabled --stop-at video <subject>` and inspect the output: subtitle block sits above the bottom 25% of the frame, text is legible at 1080×1920 without zoom, and the rounded black background is visible (not opaque, not absent).

- [X] T006 [P] [US1] In `test/services/test_instagram_subtitle_style.py`, add test `test_916_params_forced_fields` that calls `generate_video` with a `VideoParams(video_aspect="9:16", subtitle_enabled=True)` object, mocks the subtitle-path internals (skip real MoviePy encode), and asserts after the call: `params.subtitle_position == "custom"`, `params.custom_position == 67.0`, `params.text_fore_color == "#FFFFFF"`, `params.text_background_color == "#000000"`, `params.rounded_subtitle_background is True`, `params.subtitle_animation == "pop_spring"`, `params.font_size >= 80`
- [X] T007 [P] [US1] In `test/services/test_instagram_subtitle_style.py`, add test `test_169_params_unchanged` that calls the same helper path with `VideoParams(video_aspect="16:9", subtitle_enabled=True)` and asserts none of the subtitle styling fields were forced (they retain their original values)
- [X] T008 [US1] Run `python -m unittest test.services.test_instagram_subtitle_style -v` and confirm both T006 and T007 tests pass; fix any assertion mismatches in `apply_instagram_subtitle_style` before proceeding
- [ ] T009 [US1] Visually validate one 9:16 reel: run the quickstart end-to-end command (`python cli.py --video-aspect 9:16 --subtitle-enabled --stop-at video <subject>`), open the output MP4, and confirm the subtitle block sits in the upper 70–75% of the frame (clear of bottom UI zone) and text is ≥ 80px legible; note result in PR

**Checkpoint**: US1 complete — 9:16 reels show readable subtitles at the correct position.

---

## Phase 4: User Story 2 — Fixed Instagram Style on 9:16 (Priority: P2)

**Goal**: Every 9:16 reel uses the identical fixed style (white text, semi-transparent black rounded background, pop-spring animation) with no user-visible variation.

**Independent Test**: Generate two 9:16 reels in separate runs with no subtitle config changes; open both and confirm the subtitle appearance is pixel-identical (same color, background, animation, and position).

- [X] T010 [P] [US2] In `test/services/test_instagram_subtitle_style.py`, add test `test_idempotent_double_call` that calls `apply_instagram_subtitle_style(params)` twice on the same `VideoParams` object and asserts `font_size` is not reduced on the second call (i.e. `font_size == 80` or higher after two calls, never below 80)
- [X] T011 [P] [US2] In `test/services/test_instagram_subtitle_style.py`, add test `test_11_square_params_unchanged` that asserts a `VideoParams(video_aspect="1:1", subtitle_enabled=True)` passed through the same code path retains its original `subtitle_position`, `text_fore_color`, and `text_background_color` values (no override)
- [X] T012 [US2] Run `python -m unittest test.services.test_instagram_subtitle_style -v` and confirm T010 and T011 pass alongside the existing T005, T006, T007 tests
- [ ] T013 [US2] Visually confirm two 9:16 reels generated back-to-back are visually identical in subtitle style by comparing frames at the same timestamp in both MP4s; note result in PR

**Checkpoint**: US2 complete — 9:16 reels are visually consistent regardless of call count or request path.

---

## Phase 5: User Story 3 — Readability Across Diverse Backgrounds (Priority: P2)

**Goal**: The fixed white-on-black style remains legible whether the video background is light, dark, or busy.

**Independent Test**: Generate 9:16 reels over at least three distinct background types (bright daytime footage, dark/night footage, and busy high-contrast footage); confirm white text on the semi-transparent black background is readable in all three cases.

- [X] T014 [P] [US3] In `test/services/test_instagram_subtitle_style.py`, add test `test_rounded_background_alpha_is_semi_transparent` that renders a single subtitle frame using `_rounded_subtitle_background_clip(width=200, height=60, color="#000000", alpha=140, radius=16)` and asserts the alpha channel of the resulting ImageClip frame is in the range 130–150 (not fully opaque, not fully transparent)
- [X] T015 [P] [US3] In `test/services/test_instagram_subtitle_style.py`, add test `test_contrast_guaranteed_by_construction` that verifies `_get_visible_center_position` returns valid (x, y) coordinates within the container bounds for a typical 80px font subtitle block on a 1080×1920 canvas (no out-of-bounds position that would clip the text)
- [X] T016 [US3] Run `python -m unittest test.services.test_instagram_subtitle_style -v` and confirm T014 and T015 pass alongside all prior tests in the file
- [ ] T017 [US3] Visually validate readability on three background types: generate (or manually sample) a bright-clip, dark-clip, and busy-clip 9:16 reel and confirm white text on the ≈55%-opacity black background is legible in each; note results in PR

**Checkpoint**: US3 complete — the fixed style is verified readable on light, dark, and busy backgrounds.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, regression safety, and knowledge graph refresh.

- [X] T018 [P] Update `config.toml` `[ui]` section comments (or add a brief inline comment) to note that `subtitle_position`, `font_size`, `text_fore_color`, `text_background_color`, `rounded_subtitle_background`, and `subtitle_animation` settings are overridden automatically for 9:16 reels by the fixed Instagram subtitle style; do not change the values themselves
- [X] T019 [P] Run the full regression: `python -m unittest test.services.test_instagram_subtitle_style test.services.test_subtitle_background_settings -v` and confirm all tests in both files pass with no failures
- [X] T020 Run `graphify update .` from repo root and confirm the knowledge graph was refreshed without errors
- [X] T021 Create a Trello card on the IG Reel Agent backlog board ("Improve Reel Subtitles for Instagram") describing the fixed-style behavior and linking to `specs/002-improve-reel-subtitles/plan.md` (constitution Principle II prerequisite for any subsequent execution beyond spec/plan)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Stories (Phases 3–5)**: All depend on Foundational (Phase 2) completion; can proceed in parallel once Foundational is done
- **Polish (Phase 6)**: Depends on all user stories being complete

### User Story Dependencies

- **US1 (P1)**: Depends on Phase 2 only — no dependency on US2/US3
- **US2 (P2)**: Depends on Phase 2 only — independent of US1/US3
- **US3 (P2)**: Depends on Phase 2 only — independent of US1/US2

### Within Each User Story

- Test files (T005, T006, T007, T010–T015) written before corresponding implementation validation runs
- Foundation helper (T003, T004) MUST exist before any US task that depends on the override
- Visual validation tasks (T009, T013, T017) are run after the code + unit tests for that story are green

### Parallel Opportunities

- T002 and T005 are both [P] and can run in parallel with T001 (all read-only / different files)
- Within US1: T006 and T007 are [P] (both in the same test file — can run as one batch)
- Within US2: T010 and T011 are [P]
- Within US3: T014 and T015 are [P]
- Phase 6: T018 and T019 are [P]

---

## Parallel Example: User Story 1

```bash
# Write both tests in parallel (same file, but sequential edits):
Task: "T006 [US1] Add test_916_params_forced_fields in test/services/test_instagram_subtitle_style.py"
Task: "T007 [US1] Add test_169_params_unchanged in test/services/test_instagram_subtitle_style.py"

# Then run both tests together:
python -m unittest test.services.test_instagram_subtitle_style -v
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (baseline green)
2. Complete Phase 2: Foundational (T003–T005 — helper + unit test)
3. Complete Phase 3: US1 (T006–T009)
4. **STOP and VALIDATE**: generate one 9:16 reel; confirm position and font size
5. Ship / demo if the visual check passes

### Incremental Delivery

1. Setup + Foundational → foundation ready
2. US1 → visually validate 9:16 position + size (MVP)
3. US2 → validate style consistency and non-9:16 isolation
4. US3 → validate readability on varied backgrounds
5. Polish → regression tests, graphify update, Trello card

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- The `apply_instagram_subtitle_style` helper is the single source of truth for the fixed style; all assertions in tests should call it directly (not re-implement the logic)
- `font_size` uses `max(existing, 80)` — never shrinks a caller that set a larger size
- Do **not** add new `config.toml` keys for the fixed style; the style is enforced at render time
- The `SubtitleRequest` model needs no changes — it mirrors `VideoParams` and the override lives in the render layer

---

## Phase 7: Convergence

**Purpose**: Close the gap between spec/plan/tasks and the current code state. Code-level requirements (FR-001 through FR-008, SC-001 through SC-005, plan C-1 through C-4) are fully implemented and unit-tested. The two remaining open items are visual-validation tasks from Phases 3 and 4 that require generating a real 9:16 reel and inspecting the MP4 — they were left unchecked in the previous implement pass.

- [X] T022 [US1] Complete visual validation of a real 9:16 reel: run `cli.py --video-aspect 9:16 --subtitle-enabled --stop-at video` with a local test clip and confirm the subtitle block sits ≈67% down the frame, text is ≥80 px legible, white on rounded semi-transparent black background, and no black-frame or clipping artifacts appear during the pop-spring entrance (T009, FR-001/FR-002/FR-003, missing)
- [X] T023 [US2] Complete visual validation that two consecutive 9:16 reels generated without config changes show pixel-identical subtitle styling (position, color, background, animation), confirming style determinism independent of run count (T013, US2/AC2, missing)
