# Contracts: Telegram Bot Commands (FR-15)

**Transport**: `supervisor/telegram_client.py` — long-poll `getUpdates`
(timeout 50 s, loop per `poll_interval_seconds` config; on HTTP 429 sleep
`retry_after`). All replies in Farsi. `[proxy]` honored for all egress (R-7).

The bot is the sole operator surface. Every action below is completable without
a terminal or web UI.

| Command | Trigger | Effect | Spec ref |
|---------|---------|--------|----------|
| `1`–`5` | Operator replies to the 08:00 candidate list | Locks `picked_card_id` to that candidate; `picked_by: operator`; `checkpoint: cards_picked` | FR-2 |
| `retry` | After a validation-failure notification | Regenerate the script + re-validate; may repeat until pass or `miss-day` | FR-5 / FR-005 |
| `miss-day` | After a validation-failure notification | No reel built; `post_status: failed`; all 5 candidates → `unused`; day-missed alert | FR-5 / FR-005 |
| `ack-post` | After a manual (Telegram) fallback delivery | Operator confirms the manual post was done; picked card → `used` | FR-12 |
| `resume <run_id>` | Any time a non-terminal run is stuck | Load the `DailyRun` from `daily_runs.json`; continue at `checkpoint` | FR-13 |
| `refresh-key` | Buffer API key rotation | Rotate the Buffer API key (the only posting credential); persisted atomically | R-5 / R-6 |

## Outbound bot messages (bot → operator)

| Message | When | Content |
|---------|------|---------|
| Candidate list | 08:00 Tehran | 5 numbered English idea cards + "reply 1-5" |
| Script preview | After validation passes | Full Farsi script text + caption + hashtags (informational; no approval needed) |
| Validation failure | Script fails FR-17 validation | Specific failure reason + `retry` / `miss-day` prompt |
| Manual post fallback | Buffer post exhausted retries | Video file (<48 MB) + caption + "post manually, then `ack-post`" |
| Day-missed alert | Failure passes post time, or `miss-day`, or TTS all-models-fail | Reason + confirmation no reel posted |

**Note**: `review <text>` (old FR-15 card) is **not** part of this design — the
spec replaced the approval/review flow with auto-validation + `retry`/`miss-day`.
Reconcile Trello FR-15 accordingly.
