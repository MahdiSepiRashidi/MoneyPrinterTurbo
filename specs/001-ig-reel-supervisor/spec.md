# Feature Specification: IG Reel Agent — Daily Supervisor

**Feature Branch**: `[001-ig-reel-supervisor]`

**Created**: 2026-10-07

**Status**: Draft

**Input**: Automated daily pipeline that ingests books into idea cards, generates Farsi reel scripts, produces narration, music, and footage, assembles the final reel, and posts it to Instagram — with operator control via Telegram.

## Clarifications

### Session 2026-10-11

- Q: Which TTS failure conditions trigger the Gemini model fallback chain walk vs. terminal failure? → A: Only 429 (quota), 503 (capacity), and transient network errors walk the chain; 401/403/400/404 are terminal and go straight to the day-missed path without trying the next model.
- Q: How does the FR-013 backoff interact with the Gemini model chain walk? → A: The whole chain walk is one FR-013 attempt — single call per model, no per-model retries; 3 full chain walks with backoff delays (30s/120s/600s) between them.

### Session 2026-10-07

- Q: If a script fails automated validation and the operator does not reply to the `retry` / `miss-day` prompt by the deadline, what should the system do by default? → A: Auto-retry generation once; if that retry also fails, miss the day (no reel built, candidates released).

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Operator ingests a book into the idea-card pool (Priority: P1)

The operator provides a plain-text book file. The system makes a one-time LLM pass over the book, extracts atomic idea cards (one claim + supporting quote + concrete example each), and adds them to the pool of unused cards that the daily 08:00 job picks from. Re-ingesting the same book never creates duplicates.

**Why this priority**: It is the source of all downstream content. Without idea cards in the pool, there is nothing to pick, script, or post. It runs ahead of the daily cycle, not within it.

**Independent Test**: Run the ingestion command against a sample book file; confirm idea cards land in the unused pool; re-run the same file and confirm zero new cards are created.

**Acceptance Scenarios**:

1. **Given** a plain-text book file, **When** ingestion runs, **Then** one or more idea cards (each with a claim, supporting quote, and concrete example) are stored in the unused pool with deterministic IDs derived from the book, claim, and quote.
2. **Given** the same book file, **When** ingestion is run again, **Then** no duplicate cards are created (idempotent re-ingest).
3. **Given** a book section the LLM cannot cleanly extract from, **When** it produces malformed output, **Then** the malformed content is rejected and logged, and never persisted into the pool.

---

### User Story 2 — Operator picks today's card at 08:00 Tehran (Priority: P2)

At 08:00 Tehran time the operator receives 5 unused idea cards over Telegram. They reply with a number (1-5) to lock the pick. If no reply arrives by 18:00 (weekday) or 12:00 (Friday), the system picks one at random and proceeds.

**Why this priority**: This is the entry point of every daily run. Without a valid pick, no script, no reel, no post.

**Independent Test**: Trigger the 08:00 job, confirm 5 numbered cards arrive in Telegram; reply `3`, confirm `picked_card_id` is set and `picked_by: operator` is recorded.

**Acceptance Scenarios**:

1. **Given** 5+ unused cards in the store, **When** the 08:00 job fires, **Then** the operator receives 5 numbered English idea cards via Telegram; all 5 are marked `status: picked` with the `run_id` set.
2. **Given** the operator replies `4` within 10 hours, **When** the pick is locked, **Then** `picked_card_id` is set to the 4th candidate and `picked_by: operator` is recorded.
3. **Given** no operator reply by 18:00 Tehran, **When** the deadline fires, **Then** one candidate is picked at random, `picked_by: fallback` is recorded, and the flow proceeds to script generation.
4. **Given** fewer than 5 unused cards, **When** the 08:00 job fires, **Then** however many exist are sent with a "ingest more books" warning.

---

### User Story 3 — Farsi script generated and auto-validated before video build (Priority: P3)

The system generates a TTS-ready Farsi reel script (150-220 words) from the picked card and runs it through a normalization + validator pass. When the script passes all automated checks, the media pipeline proceeds automatically — no operator approval step is required. When a script fails validation, the operator is notified over Telegram with the specific failure reason and offered two choices: `retry` (regenerate the script and re-validate) or `miss-day` (skip today's reel). If the operator does not respond by the deadline, the system auto-retries generation once; if that retry also fails validation, the day is missed (no reel built) and the candidates are released.

**Why this priority**: The script is the creative core. Automated validation gates content quality without blocking the daily flow on a routine approval step, but a failure still surfaces to the operator with actionable options rather than silently dropping the day.

**Independent Test**: Provide a valid idea card, trigger script generation, confirm a passing script starts the media stages automatically; then trigger a failing validation and confirm the operator receives the failure reason plus `retry` / `miss-day` options, that `retry` re-runs generation while `miss-day` skips the reel and releases the candidates, and that an unanswered deadline auto-retries once before missing the day.

**Acceptance Scenarios**:

1. **Given** a picked card, **When** script generation completes, **Then** a 150-220-word Farsi script with correct ZWNJ, harakat, and punctuation density is produced and stored on the run.
2. **Given** the script passes all automated validation checks, **When** validation succeeds, **Then** media stages (TTS, BGM, clip selection, encode) begin automatically — no operator approval is required.
3. **Given** the script fails an automated validation check, **When** validation fails, **Then** the operator receives the specific failure reason via Telegram along with two options: `retry` (regenerate + re-validate) and `miss-day` (skip the reel).
4. **Given** a validation failure, **When** the operator replies `retry`, **Then** the script is regenerated and re-validated; this option may be exercised until it passes or the operator chooses `miss-day`.
5. **Given** a validation failure, **When** the operator replies `miss-day`, **Then** no reel is built or posted, the day-missed alert is recorded, and all 5 candidate cards are released to `unused` so they may be suggested again on a future day.
6. **Given** a validation failure with no operator reply, **When** the deadline arrives, **Then** the system auto-regenerates and re-validates once; if that retry passes, the media pipeline proceeds automatically; if it fails, the day is missed (no reel built, day-missed alert recorded) and all 5 candidate cards are released to `unused`.

---

### User Story 4 — Final reel assembled and posted to Instagram (Priority: P4)

Once the script passes automated validation, the system generates Farsi TTS narration (60-90s), fetches daily background music (no reuse), selects semantically-matching stock footage (30-day deduplication), assembles the final 1080x1920 reel (≤48 MB), uploads it to a public media host, and posts it to Instagram via Buffer at 20:00 (weekday) / 14:00 (Friday) Tehran.

**Why this priority**: The post is the visible outcome; without it the entire daily cycle has no business value.

**Independent Test**: With a valid `DailyRun` whose script has passed validation, run the media + post stages; confirm a ≤48 MB 9:16 MP4 is produced, a public URL is generated, the Buffer post reaches `sent` status, and the picked card transitions to `used`.

**Acceptance Scenarios**:

1. **Given** a script that passed validation, **When** TTS is generated, **Then** the narration MP3 is 60-90s; if the duration is out of range after two voice-rate adjustments, the script is re-validated and regenerated; if TTS is rate-limited, the system falls back to weaker Gemini TTS models and retries, and only if all configured models fail does the day-missed path trigger (no reel built, operator informed via Telegram).
2. **Given** a valid narration, **When** BGM is fetched, **Then** the track is not the same as yesterday's; if Pexels Audio is unavailable the built-in fallback pool is used.
3. **Given** valid audio + BGM, **When** clips are selected, **Then** no clip id appears in the last 30 days of usage; clips with very high download counts are suppressed.
4. **Given** all media assembled, **When** the reel is encoded, **Then** the final file is 1080x1920, 60-90s, ≤48 MB with Farsi subtitles burned in using a Farsi-capable font.
5. **Given** a valid reel, **When** it is posted via Buffer, **Then** the Buffer post reaches `sent` status and the picked card is marked `used`.
6. **Given** the Buffer post fails after all retries, **When** the fallback path fires, **Then** the video file + caption are sent to the operator via Telegram for manual posting; `post_status: manual` is recorded.

---

### Edge Cases

- What happens when the TTS provider is rate-limited (Gemini free tier = 10 requests/day)? The system walks the configured Gemini TTS model fallback chain (single call per model, no per-model retries); 429/503/transient errors advance to the next model, while 401/403/400/404 are terminal and skip the chain entirely. The whole chain walk is one FR-013 attempt (3 backoff delays between full walks). If every walk fails, the day is missed and the operator is informed of the reason via Telegram.
- How does the system handle a day when the script fails automated validation? The operator is notified via Telegram with the specific failure reason and offered `retry` / `miss-day`; `retry` regenerates and re-validates, `miss-day` releases all 5 candidate cards to `unused`, records the day-missed alert, and no reel is built. If the operator does not respond by the deadline, the system auto-retries generation once; if that retry also fails, the day is missed and the candidates are released to `unused`.
- What happens when the public media host is unreachable at post time? Buffer's `createPost` returns an error; after 3 retry attempts the manual fallback path (Story 4, scenario 6) is triggered.
- What happens when fewer than 5 unused cards exist at 08:00? However many exist are sent with a warning; if zero exist, the operator receives an "ingest more books" alert and the day is skipped.
- What happens when a book file is empty or too short to yield a meaningful idea card? Ingestion produces no cards and logs a warning; the unused pool is unchanged and the daily flow is not affected.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST ingest a plain-text book and extract atomic idea cards (claim + supporting quote + concrete example) via a one-time LLM pass; re-ingest of the same file MUST be idempotent (no duplicate card IDs).
- **FR-002**: At 08:00 Tehran, system MUST send 5 unused idea cards to the operator over Telegram; the operator replies 1-5 to lock the pick.
- **FR-003**: If no operator reply by 18:00 Tehran (weekday) or 12:00 Tehran (Friday), system MUST pick one candidate at random and proceed without further operator input.
- **FR-004**: System MUST generate a 150-220-word Farsi reel script from the picked card, TTS-ready (correct ZWNJ, harakat, prosody punctuation), with a rotating hook type that does not repeat within the last 7 days.
- **FR-005**: System MUST validate the generated script against TTS-readiness rules before building any media; a script that passes validation MUST proceed automatically to the media pipeline without operator input; a script that fails MUST notify the operator via Telegram with the specific failure reason and offer a `retry` (regenerate + re-validate) and a `miss-day` option; if the operator does not respond by the deadline the system MUST auto-retry generation once, and if that retry also fails the day is missed (no reel built, day-missed alert recorded, candidates released to `unused`).
- **FR-006**: System MUST generate a Farsi TTS narration (60-90s) from the validated script via a pluggable provider; the provider switch MUST be config-only. On a hard TTS failure, the system MUST walk an ordered, config-driven fallback chain of Gemini TTS models and succeed on the first model with remaining daily budget; no Edge-TTS or other non-Gemini provider MUST ever be used as a TTS fallback. Only when every configured Gemini model fails does the FR-013 day-missed alert path trigger. **Error classification for chain walk**: only 429 (quota exceeded), 503 (service unavailable/capacity), and transient network errors trigger advancement to the next model in the chain. Authentication (401/403), bad-request (400), and model-not-found (404) errors are terminal: they MUST NOT advance the chain and MUST route directly to the day-missed path with the specific error reason recorded.
- **FR-007**: System MUST fetch daily background music that has not been used the previous day; if the external music API is unavailable, the system MUST fall back to a built-in music pool.
- **FR-008**: System MUST select stock video clips that are semantically fit, 30-day deduplicated, and suppress clips with download counts above a configured threshold.
- **FR-009**: System MUST assemble the final reel as 1080x1920 (9:16), 60-90s, ≤48 MB, with burned Farsi subtitles using a Farsi-capable font, at a configured CRF and bitrate cap.
- **FR-010**: System MUST generate a 1-2 line Farsi caption (not a verbatim repeat of the narration) with exactly one follow+bio CTA, plus 3-5 Farsi-first hashtags, and store both on the run.
- **FR-011**: System MUST post the reel to Instagram via the Buffer middleware at 20:00 Tehran (weekday) / 14:00 Tehran (Friday), using a public non-expiring media URL; the picked card MUST transition to `used` only when the Buffer post reaches `sent` status.
- **FR-012**: If the Buffer post fails after all retries, system MUST send the video file + caption to the operator via Telegram for manual posting; `post_status: manual` MUST be recorded; the operator confirms the manual post via a dedicated command.
- **FR-013**: Every pipeline stage MUST be wrapped in a 3-attempt retry with exponential backoff (30s, 120s, 600s); after the primary LLM provider exhausts retries, a fallback provider MUST be attempted once; checkpoint MUST advance only on success. For the TTS stage specifically (FR-006), the entire Gemini model chain walk counts as a single FR-013 attempt: each model in the chain receives one call (no per-model retries), and the 3 backoff delays apply between full chain walks, not between individual models.
- **FR-014**: System MUST support switching the LLM provider via configuration alone (no code changes); a `resume <run_id>` command MUST allow the operator to continue a failed run from its last checkpoint.
- **FR-015**: The Telegram bot MUST be the sole operator surface; all operator actions (card pick, validation-failure retry / miss-day choice, manual post confirmation, resume, key refresh) MUST be completable entirely through it, with all replies in Farsi.
- **FR-016**: System MUST ship as a single Docker image containing the video pipeline, the supervisor scheduler, and the Telegram bot; the container MUST run with `TZ=Asia/Tehran` and resume any non-terminal run on startup.

### Key Entities

- **IdeaCard**: An atomic unit of content extracted from a book. Fields: deterministic ID (from book+claim+quote), claim text, supporting quote, concrete example, source book, status (`unused` → `picked` → `used`), picked date, run ID.
- **Candidate Set**: The 5 idea cards sent to the operator at 08:00. All 5 are marked `picked` with the day's `run_id` so they are not re-sent as candidates on a later day. At day end: the picked card that was posted (or manually ack'd) becomes `used`; the 4 unpicked candidates are released back to `unused` so they may be suggested again on a future day. If the day's script fails automated validation, all 5 candidates are released back to `unused` so they may be suggested again on a future run.
- **DailyRun**: One daily pipeline execution. Fields: run ID, candidate card IDs, picked card ID, picked-by (`operator` / `fallback`), checkpoint (stage enum), script status, caption, hashtags, post status (`pending` / `sent` / `failed` / `manual`), last error, retry count.
- **ClipUsageLog**: Records which stock clip IDs were used on which dates, pruned after 30 days. Enables deduplication across days.
- **HookRotationLog**: Records the hook type used on each of the last 7 days. Prevents consecutive same-type hooks.
- **MusicUsageLog**: Records which BGM track ID was used on which date. Prevents same-track reuse the next day.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: At least one reel is successfully posted to Instagram every day the operator is available, with the full pipeline (pick → validate → build → post) completing automatically without manual intervention beyond the card pick.
- **SC-002**: 100% of generated scripts pass TTS-readiness validation before the media pipeline runs; zero unvalidated scripts are ever built or posted.
- **SC-003**: The final reel is always 1080x1920, 60-90 seconds, ≤48 MB, and has no unrendered subtitle glyphs (tofu boxes) in Farsi.
- **SC-004**: No stock clip ID is reused within a 30-day window; no BGM track is reused on consecutive days.
- **SC-005**: On Buffer post failure, the operator receives the video file + caption via Telegram within 5 minutes of the failure, enabling manual posting the same day.
- **SC-006**: The operator can complete the full daily workflow (pick → post confirmed) entirely through the Telegram bot without touching a terminal or web UI.

## Assumptions

- The operator has a single Telegram account that the bot polls; all interactions are one-to-one between the bot and this account.
- A paid SOCKS5 proxy is configured in `config.toml` and is required for outbound calls to Buffer, Telegram, and any LLM provider not on a directly-reachable endpoint from the production host.
- Buffer middleware owns the Meta app and Instagram channel; the operator does not hold a Meta developer account.
- The Buffer API key is the single posting credential; key rotation is a manual ops task via the `refresh-key` command.
- Pexels or Pixabay (config-driven `clip_source`) provides stock footage; Pexels has paused new key issuance so Pixabay is the active source with Pexels as a config alternative.
- Gemini TTS free tier (10 req/day) is sufficient for development; production uses paid Gemini TTS.
- The production host is CPU-only Linux; no GPU workloads or Colab dependencies are in scope for v1.
- Vazirmatn (OFL) font files are committed to `resource/fonts/` and resolved by the MPT video service for subtitle burning.
- `graphify` knowledge graph is maintained incrementally after every code change to keep agent and developer navigation current.
