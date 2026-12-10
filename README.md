<div align="center">

# IG Reel Agent — Autonomous AI Video Pipeline

### An end-to-end system that turns a book into a daily, narrated, subtitled vertical video and publishes it to Instagram — on a schedule, with AI doing the writing, editing, and voiceover.

[![Status](https://img.shields.io/badge/Status-Working_end--to--end-2ea44f?style=for-the-badge)](#)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](#)
[![LLM](https://img.shields.io/badge/AI-LLM_TTS_+_Vision-blueviolet?style=for-the-badge)](#)
[![License](https://img.shields.io/badge/License-MIT-lightgrey?style=for-the-badge)](LICENSE)

</div>

---

## The Problem

Producing short-form video content consistently is one of the hardest parts of running a
social media brand. Every single day you have to:

1. **Find something worth saying** — a fresh, genuinely useful idea.
2. **Write a script** that hooks in the first three seconds and holds attention.
3. **Record a voiceover** (or pay for one).
4. **Find matching b-roll footage**, trim it, and time it to the narration.
5. **Add burned-in subtitles**, background music, and render it in the right aspect ratio.
6. **Write the caption and hashtags**, then **publish** it to Instagram at the right time.

That's 30–60 minutes of skilled, repetitive work *every day* — and it's easy to skip one day,
then another, until the channel goes cold. Human creators and small marketing teams routinely
burn out on exactly this loop.

## The Solution

**IG Reel Agent** automates that entire pipeline. It runs as a long-lived background service that,
every day, takes a pool of ideas, picks one, writes a ready-to-narrate script, generates a Farsi
voiceover, sources and ranks relevant footage, assembles a captioned 9:16 video, and publishes it
to Instagram at the scheduled time — **with a human in the loop only where it matters**.

```
   A book  ──►  Idea cards  ──►  Daily pick  ──►  AI script  ──►  Voiceover
                                                                      │
   Instagram  ◄──  Publish (Buffer)  ◄──  Final Reel  ◄──  Footage + subtitles
```

The operator opens their phone, sees the day's five candidate ideas in **Telegram**, picks one
(or lets the deadline fallback pick automatically), and the machine does the rest. If anything
goes wrong, they get a clear Telegram alert and a one-word command to retry or skip the day.

> This is a production-grade reference implementation: every stage has retries, checkpointing,
> fallbacks, and an operator control surface. It is designed to run unattended and recover itself.

---

## What Makes It Interesting

### 📚 It turns a book into a content calendar
You feed it a book (plain text, Markdown, or PDF). It chunks the text, sends each chunk to an
LLM with a carefully engineered prompt, and extracts **"idea cards"** — each one a single,
generalizable, actionable lesson with a supporting quote, example, and type. Vague or
non-teachable passages are rejected, not dumped into the queue. The result is a durable content
backlog generated once and drawn from for weeks.

### 🧠 The LLM is constrained, not trusted blindly
Every LLM output is validated against a strict contract before it's used:
- **Scripts** must be 150–220 Farsi words, TTS-ready (correct numbers, half-spaces, punctuation),
  with a hook type that matches the day's rotation, plus a caption and hashtags that follow a
  length + call-to-action contract. A bad script never silently becomes the day's reel.
- **Footage** is chosen semantically: the LLM derives search terms from the script, then *ranks*
  candidate clips — but if ranking fails, the system falls back to keyword order rather than
  shipping nothing.

### 🔁 Self-healing by design
The whole pipeline runs through a single retry/backoff wrapper:
- **3 attempts with backoff** (30s → 2m → 10m) per stage.
- **Per-stage checkpointing** so a crash mid-way resumes at the failed stage, never from scratch.
- **Fallback chains** for voiceover models: if one model hits its daily quota, it walks down a
  quality-ordered list so the reel keeps moving.
- **A "day missed" alert** fires *only* after the post deadline has actually passed — a failure
  in the morning is just retried, not escalated.

### 📱 Telegram is the control room
The operator never touches a terminal. A long-poll Telegram bot accepts plain commands —
`1`–`5` to pick the day's idea, `retry` / `miss-day` to recover, `ack-post` to confirm a manual
fallback, `resume <id>` to restart a stuck run. Sending the video is handled automatically via
the **Buffer** API, so the operator doesn't need a Meta developer account or app review.

### 🧱 Built as part of a real, mature codebase
This agent is a **custom automation layer built on top of [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo)**,
an open-source (MIT) short-video generator with a full video/TTS/subtitle engine, WebUI, REST API,
and CLI. The agent adds the autonomous, scheduled, operator-facing pipeline on top — and reuses
the mature rendering engine rather than reinventing it. See
[Credits & attribution](#credits--attribution).

---

## How It Works (architecture)

```mermaid
flowchart TB
    subgraph Ingest["1. Idea Generation (one-time)"]
        BOOK["Book / PDF"] --> CHUNK["Chunk + overlap"]
        CHUNK --> EXTRACT["LLM card extraction\n+ validation"]
        EXTRACT --> CARDS[(Idea cards\nJSON store)]
    end

    subgraph Daily["2. Daily Orchestration (scheduler, Tehran time)"]
        PICK["08:00 pick job"] --> SHORTLIST["5 candidate ideas"]
        SHORTLIST --> TG["Telegram shortlist"]
        TG --> OP["Operator picks 1-5"]
        DEADLINE["Pick deadline fallback"] -.-> LOCK
        OP --> LOCK["Lock pick -> DailyRun"]
    end

    subgraph Pipeline["3. Production pipeline (retry + checkpoint per stage)"]
        SCRIPT["Script stage\nLLM + validate"] --> APPROVE{"Auto-valid?"}
        APPROVE -->|ok| TTS["TTS stage\nFarsi voiceover + duration gate"]
        TTS --> CLIPS["Clips stage\nLLM terms -> search -> rank"]
        CLIPS --> VIDEO["Video stage\nrender 9:16 + subtitles + BGM"]
    end

    subgraph Post["4. Publish"]
        HOST["Host MP4 (Cloudinary/R2)"] --> BUFFER["Buffer API -> Instagram Reel"]
        BUFFER --> SENT["Poll until 'sent'"]
    end

    CARDS --> PICK
    LOCK --> SCRIPT
    VIDEO --> HOST
    SENT -.-> TG

    subgraph Engine["Shared engine (MoneyPrinterTurbo)"]
        MPT["TTS providers · material search · subtitle · moviepy render"]
    end
    TTS -.-> MPT
    CLIPS -.-> MPT
    VIDEO -.-> MPT
    DOM["JSON stores: atomic writes + file locks\n(DailyRun, IdeaCard, hook & clip & music usage)"] --- Daily
```

The **agent code lives in [`supervisor/`](supervisor/)**; the rendering primitives live in
[`app/services/`](app/services/).

## The Daily Run, Step by Step

| Stage | What happens | Safety net |
| ----- | ------------ | ---------- |
| **Pick** | 5 unused idea cards are drawn (random or LLM-ranked). The operator picks one via Telegram, or a deadline job picks the best automatically. | Fallback pick so a quiet day still ships. |
| **Script** | LLM writes a TTS-ready Farsi script from the chosen card, with a rotated hook type, caption, and hashtags. | Validated against word count, TTS rules, CTA, and hashtag contract; failures go back to the operator with `retry`/`miss-day`. |
| **Voiceover** | The validated script is synthesized with a Farsi voice. | Duration gate (60–90s); tunes speaking rate and regenerates the script if needed; walks a model fallback chain on quota errors. |
| **Clips** | LLM derives stock-footage terms, searches portrait clips, dedupes against 30 days of usage, ranks semantically, downloads the best. | Ranking failure falls back to keyword order; dedup always enforced. |
| **Render** | Narration + clips + burned-in Farsi subtitles + optional music are assembled into a 1080×1920 MP4. | Reuses the MoneyPrinterTurbo renderer; idempotent (reuses an already-built video). |
| **Publish** | The MP4 gets a public URL and is posted as an Instagram Reel through Buffer; the run waits until the post is confirmed `sent`. | Manual fallback + `ack-post` if posting fails; day-missed alert gated on the post deadline. |

Each stage advances a persisted **checkpoint** only on success, so a failure or restart resumes
exactly where it stopped — never re-spending LLM quota or re-posting a finished reel.

---

## Operator Commands (Telegram)

```
1 … 5            pick the day's idea from the shortlist
retry            regenerate + re-validate today's script
miss-day         skip today, release the cards back to the pool
ack-post         confirm a manual (Telegram) post was completed
resume <run_id>  resume a non-terminal run from its checkpoint
refresh-key <k>  rotate the Buffer API key
serve            (CLI) start the scheduler + bot + on-start resume
```

## Technology

| Area | Used |
| ---- | ---- |
| **Language** | Python 3.11+ |
| **Orchestration** | Custom in-process scheduler (Tehran timezone), threaded long-poll bot |
| **AI** | LLM providers via OpenRouter/LiteLLM for cards, scripts, and clip ranking; Gemini TTS for Farsi voiceover |
| **Media** | MoneyPrinterTurbo engine — moviepy, faster-whisper/Edge subtitles, Pexels/Pixabay/Coverr stock footage |
| **Operator surface** | Telegram Bot API |
| **Publishing** | Buffer GraphQL API → Instagram Reels; Cloudinary / Cloudflare R2 for public media hosting |
| **Storage** | Locked, atomic JSON stores (cross-platform file locking) |
| **Testing** | `pytest` — 89 test files; offline tests with injected LLM/Telegram/network seams |

## Project layout (the agent)

```
supervisor/
├── __main__.py        # CLI: serve, ingest-books, pick-send, retry, miss-day, ack-post, resume
├── scheduler.py       # 30s tick loop, weekday/Friday job times (Tehran)
├── daily.py           # candidate picking + daily-run lifecycle
├── flow.py            # retry/backoff/checkpoint engine + script/TTS/video/post stages
├── scriptgen.py       # Farsi script generation + validation (skill-driven)
├── ingest.py          # book → idea cards (chunking + LLM extraction)
├── clip_rank.py       # stock-footage search, dedup, semantic ranking
├── bgm_pexels.py      # background music selection
├── farsi_norm.py      # TTS-ready Farsi normalization + validation
├── telegram_bot.py    # long-poll operator command surface
├── buffer.py          # Buffer GraphQL posting client
├── media_host.py      # public MP4 URL provider (Cloudinary / R2)
└── store.py           # atomic, file-locked JSON stores
```

## Quick start

```bash
# 1) install
uv python install 3.11
uv sync --frozen

# 2) configure (see config.example.toml -> [supervisor])
cp config.example.toml config.toml   # fill Telegram, LLM, TTS, Buffer, media-host keys

# 3) build the idea pool from a book (one-time)
uv run python -X utf8 -m supervisor ingest-books path/to/book.txt

# 4) run the scheduler + Telegram bot
uv run python -X utf8 -m supervisor serve
```

This agent shares the MoneyPrinterTurbo rendering engine. For the full WebUI, REST API, CLI and
provider setup of that engine, see the upstream documentation kept in
[`README-upstream.md`](README-upstream.md) and [`docs/`](docs/).

## Testing

```bash
uv run pytest test/            # pipeline tests (LLM/Telegram/network seams are injected)
```

## Screenshots

| Telegram daily pick | Published Reel |
| ------------------- | -------------- |
| _(add `docs/screenshots/telegram-pick.png`)_ | _(add `docs/screenshots/reel.png`)_ |

---

## Credits & attribution

This repository is a **fork of [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo)**
(MIT License, © Harry), a mature open-source short-video generation engine. That upstream provides
the video/TTS/subtitle/material primitives, WebUI, REST API, and CLI.

The **custom work presented here** is the autonomous **IG Reel Agent** (`supervisor/` package):
scheduled daily orchestration, idea-card generation from books, LLM script/clip ranking with strict
validation, self-healing retry/checkpoint execution, a Telegram operator control surface, and
automated Instagram publishing via Buffer. It is built *on top of* the upstream engine and reuses
its renderer rather than duplicating it.

## License

Released under the **MIT License** — see [LICENSE](LICENSE). The MIT license and original copyright
notice are preserved as required for this fork.

---

<div align="center">
<sub>Python · LLM · TTS · Telegram · Buffer · moviepy — an autonomous content pipeline</sub>
</div>
