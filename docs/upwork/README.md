# Upwork Project Assets

Copy for the Upwork portfolio project and architecture diagrams (exported PNGs sit next to this file).

## Title

Autonomous AI Video Agent | Book-to-Instagram Reel Pipeline (Python + LLM)

## Description (<= 600 chars)

Built an end-to-end AI agent that turns a book into a daily, narrated, captioned Instagram Reel — hands-free. It generates "idea cards" from books, picks one daily, writes a TTS-ready script with an LLM, synthesizes a Farsi voiceover, semantically ranks stock footage, and renders a 9:16 video, then auto-publishes via Buffer. Self-healing pipeline with retries, checkpoints, model fallbacks, and a Telegram bot for operator control. Python, LLM/TTS, moviepy, etc. Extends the open-source MoneyPrinterTurbo engine.

## Skills

1. Python
2. AI Agent / LLM Integration
3. Text-to-Speech (TTS)
4. API Integration (Telegram, Buffer)
5. Automation & Task Scheduling

## Architecture Images

Rendered PNGs (attach on Upwork):
- `diagram-1-overview.png` — high-level pipeline (idea generation → daily orchestration → production → publish → shared engine)
- `diagram-2-run-flow.png` — one daily run as a sequence (pick → script → voiceover → clips → render → post, with failure branches)
- `diagram-3-reliability.png` — self-healing execution (retries, backoff, checkpointing, model fallbacks, recovery commands)

Regenerate diagrams: `node docs/upwork/render-mermaid.cjs`
Regenerate cover: `node docs/upwork/render-cover.cjs`
