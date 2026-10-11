# Research: IG Reel Agent — Daily Supervisor

**Date**: 2026-10-07
**Resolves**: Technical Context unknowns + integration patterns from plan.md

All NEEDS CLARIFICATION items from the plan are resolved below. No unresolved
clarifications remain.

## 1. Public media host for Buffer (R-9 revised)

**Decision**: `supervisor/media_host.py` behind `[supervisor] buffer_media_host`,
default **Cloudinary** (free tier); alternative **Cloudflare R2** public bucket.

**Rationale**: Buffer's GraphQL API has no upload endpoint — each reel must be a
stable, public, **non-expiring** URL that Buffer fetches at publish time. Live-verified
2026-10-01: Cloudinary-hosted MP4 → Reel `status: sent`. GCS sample bucket → 403 and
`filesamples.com` → bot-blocked both fail Buffer's fetch ("Video could not be read from
its URL"), so signed/expiring or bot-protected hosts are excluded.

**Alternatives considered**:
- Signed/expiring URLs — rejected: Buffer fetches at a later time; the URL must be live
  at publish, not at upload.
- GCS / `filesamples.com` — rejected: 403 / bot-blocked, verified.

## 2. TTS provider + rate-limit fallback

**Decision**: Default Farsi TTS = Gemini 3.8 Flash TTS + prebuilt voice **Charon**
(config `tts_voice = "gemini:Charon"`), Edge-TTS `fa-IR-DilaraNeural` kept as a
key-free fallback only. On a TTS 429 / rate-limit the FR-13 retry/backoff path runs;
per the spec clarification, the system falls back to weaker Gemini TTS models and
retries, and only if all configured models fail does the day-missed path trigger.

**Rationale**: Auditioned Edge-TTS (flat question intonation), Azure (deferred), Fish
Audio Farsi (weak accents); Charon delivered the best Farsi prosody. Free tier = 10
req/day; production = paid Gemini TTS.

## 3. LLM provider abstraction + fallback

**Decision**: Primary = **Agnes** (`agnes-3.0-flash`, OpenAI-compatible, free 512K
context), fallback = **Gemini** (`gemini-flash-latest`). Switching is config-only
(FR-14); the fallback fires exactly once when the primary exhausts retries. The
operator retracted the earlier "Agnes → Gemini supersession" — Agnes stays a
first-class registered provider.

**Rationale**: Constitution Principle III (provider abstraction). Any registered
provider works from config alone; no code change on provider switch.

## 4. Scheduling — our-side, immediate post (R-4)

**Decision**: Keep the built MP4 on our side; build at 19:55/13:55 Tehran and
`Buffer ShareMode: shareNow` at 20:00/14:00 Tehran. The Meta-side `publish_time` POC
is dropped.

**Rationale**: No operator Meta dev account; Buffer owns the Meta app. `shareNow`
survives the Buffer switch and is simplest to reason about.

## 5. Egress through SOCKS5 proxy (R-7)

**Decision**: All outbound calls (Buffer, Telegram, non-directly-reachable LLMs) honor
`[proxy]` (SOCKS5 relay, `socks5h` remote-DNS). `requests` needs **PySocks**;
`buffer.py` and the Telegram client build a `proxies` dict from `[proxy]`.

**Rationale**: Production host is network-restricted; verified live 2026-10-02 that
Buffer, Telegram, and Graph reachability work through the relay.

## 6. Two execution paths (R-10, verified live)

**Decision**:
- **Media stages** call MPT's module-level functions directly:
  `generate_audio`, `generate_subtitle`, `get_video_materials`,
  `generate_final_videos` (synthetic `task_id = f"sup-{date}-{uuid8}"`, not registered
  in any task manager).
- **Text/LLM stages** call `app.services.llm._generate_response(prompt, app_config)`
  (line 257, **raw/un-scrubbed** — JSON, `#`, arrays survive). The supervisor MUST NOT
  reuse MPT's `generate_script`/`generate_terms` because those scrub `*`,`#`,`[..]`.

**Rationale**: Verified live via `supervisor/r10_check.py` — full media chain produced
a 9:16 `final-1.mp4` (~1.0 MB, ≤48 MB) with no task-manager conflict; un-scrubbed JSON
round-tripped correctly.

## 7. Deterministic card ids for idempotent ingest (R-11)

**Decision**: card id = `sha1(f"{book}|{claim}|{quote}")[:32]` formatted UUID-style.
Re-ingest upserts, never duplicates.

**Rationale**: Content-derived key makes re-running the same book a no-op.

## 8. Out of scope (R-8 / R-13)

- No Google Colab, no local GPU, no local model hosting (v1 = hosted LLM via config).
- OQ-3 (landing page) and OQ-4 (channel handle) out of build scope; CTA copy is the
  fixed "follow + link in bio" with no live link yet.

## 9. Farsi TTS-ready normalization (R-2 / FR-17)

**Decision**: Rule-based `farsi_norm.py` (`normalize()` + `validate()`), not LLM-only —
joins required-ZWNJ words, inserts harakat on ambiguous tokens, clamps punctuation
density. Non-empty `validate()` flags → `needs_review`, never auto-post.

**Rationale**: Deterministic and testable against a Farsi fixture corpus; LLM-only
normalization is non-deterministic and harder to gate.
