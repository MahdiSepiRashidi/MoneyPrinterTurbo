"""FR-15 Telegram long-poll command bot (sole operator surface).

Receives operator commands via getUpdates long-poll:
- 1–5: lock pick on the day's candidate cards
- retry: re-generate + re-validate the script (FR-5)
- miss-day: skip today's reel, release cards, flag day-missed (FR-5)
- ack-post: confirm manual (Telegram) post was done (FR-12)
- resume <run_id>: resume a non-terminal DailyRun from checkpoint (FR-13)
- refresh-key <key>: rotate Buffer API key (R-5/R-6)

All replies in Farsi. [proxy] honored for all egress (R-7).
"""

from __future__ import annotations

import json
import sys
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import requests
from loguru import logger

from supervisor.config import load_supervisor_config
from supervisor.daily import DailyRunStore, IdeaCardStore, lock_pick
from supervisor.flow import TERMINAL_CHECKPOINT, now_tehran, resume_run
from supervisor.store import DailyRun

TG_API = "https://api.telegram.org"


def _load_proxies() -> Optional[dict]:
    """Read [proxy] from config.toml for Telegram egress (R-7)."""
    cfg = load_supervisor_config()
    if not cfg.proxy_enabled:
        return None
    try:
        with open("config.toml", "rb") as handle:
            proxy = (tomllib.load(handle).get("proxy") or {})
    except Exception:  # noqa: BLE001
        return None
    out: dict[str, str] = {}
    if proxy.get("http"):
        out["http"] = str(proxy["http"])
    if proxy.get("https"):
        out["https"] = str(proxy["https"])
    return out or None


@dataclass
class BotConfig:
    bot_token: str
    chat_id: str
    timeout: int = 60


class TelegramBot:
    """Long-poll Telegram bot for operator commands."""

    def __init__(self, config: BotConfig) -> None:
        self.config = config
        self.base_url = TG_API
        self.offset: Optional[int] = None
        self._running = False

    def _current_proxies(self) -> Optional[dict]:
        """Re-read proxy config on each request so proxy_enabled changes take effect."""
        return _load_proxies()

    def _post(self, method: str, **params) -> dict:
        url = f"{self.base_url}/bot{self.config.bot_token}/{method}"
        for attempt in range(3):
            response = requests.post(
                url,
                params=params,
                timeout=self.config.timeout,
                proxies=self._current_proxies(),
            )
            if response.status_code == 429:
                retry_after = (response.json().get("parameters") or {}).get("retry_after", 5)
                logger.warning("Telegram 429; sleeping {}s", retry_after)
                time.sleep(retry_after)
                continue
            if response.status_code >= 400:
                raise RuntimeError(f"Telegram {method} failed ({response.status_code}): {response.text}")
            body = response.json()
            if not body.get("ok"):
                raise RuntimeError(f"Telegram {method} rejected: {body}")
            return body
        raise RuntimeError(f"Telegram {method}: still rate-limited after retries")

    def get_updates(self) -> list[dict]:
        params = {"timeout": 50, "allowed_updates": ["message"]}
        if self.offset is not None:
            params["offset"] = self.offset
        data = self._post("getUpdates", **params)
        return data.get("result", [])

    def send_message(self, text: str, **params) -> dict:
        return self._post("sendMessage", chat_id=self.config.chat_id, text=text, **params)

    def _handle_update(self, update: dict) -> None:
        message = update.get("message")
        if not message:
            return
        chat_id = str(message.get("chat", {}).get("id"))
        if chat_id != self.config.chat_id:
            logger.warning("Ignoring message from unauthorized chat: {}", chat_id)
            return

        text = (message.get("text") or "").strip()
        if not text:
            return

        logger.info("Telegram command from operator: {}", text)

        try:
            if text.isdigit() and 1 <= int(text) <= 5:
                self._handle_pick(int(text))
            elif text == "retry":
                self._handle_retry()
            elif text == "miss-day":
                self._handle_miss_day()
            elif text == "ack-post":
                self._handle_ack_post()
            elif text.startswith("resume "):
                run_id = text.split(" ", 1)[1].strip()
                if run_id:
                    self._handle_resume(run_id)
            elif text.startswith("refresh-key "):
                new_key = text.split(" ", 1)[1].strip()
                if new_key:
                    self._handle_refresh_key(new_key)
            else:
                self.send_message(
                    "دستور نامعتبر. گزینه‌ها:\n"
                    "1–5 — انتخاب کارت\n"
                    "retry — بازتولید اسکریپت\n"
                    "miss-day — لغو امروز\n"
                    "ack-post — تأیید انتشار دستی\n"
                    "resume <run_id> — ادامه اجرا\n"
                    "refresh-key <key> — بروزرسانی کلید بافر"
                )
        except Exception as exc:  # noqa: BLE001
            logger.error("Telegram command failed: {}", exc)
            self.send_message(f"⚠️ خطا در پردازش دستور: {exc}")

    def _handle_pick(self, number: int) -> None:
        """Operator replied 1–5 to the candidate list."""
        store = DailyRunStore()
        date_str = now_tehran().date().isoformat()
        run = store.get_by_date(date_str)
        if not run:
            self.send_message("❌ اجرای امروز یافت نشد.")
            return
        if run.picked_card_id:
            self.send_message("✅ کارت قبلاً انتخاب شده است.")
            return
        if not 1 <= number <= len(run.candidate_card_ids):
            self.send_message(f"❌ عدد نامعتبر. بین ۱ و {len(run.candidate_card_ids)} بفرستید.")
            return
        try:
            run = lock_pick(run.run_id, number, store=store)
        except (KeyError, ValueError) as exc:
            self.send_message(f"❌ {exc}")
            return
        self.send_message(
            f"✅ کارت شماره {number} قفل شد.\n"
            f"کارت: {run.picked_card_id}\n"
            "ساخت ریل آغاز می‌شود..."
        )
        # Trigger the pipeline immediately
        try:
            result = resume_run(run.run_id, cfg=load_supervisor_config(), store=store)
            self.send_message(
                f"🚀 خط لوله آغاز شد.\n"
                f"چک‌پوینت: {result.checkpoint}\n"
                f"وضعیت انتشار: {result.post_status}"
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("Resume after pick failed: {}", exc)
            self.send_message(f"⚠️ خطا در آغاز خط لوله: {exc}")

    def _handle_retry(self) -> None:
        """FR-5: re-generate + re-validate the script."""
        from supervisor import approval
        store = DailyRunStore()
        idea_store = IdeaCardStore()
        date_str = now_tehran().date().isoformat()
        run = store.get_by_date(date_str)
        if not run:
            self.send_message("❌ اجرای امروز یافت نشد.")
            return
        if not run.validation_failed:
            self.send_message("❌ اسکریپت در حالت اعتبارنامه نیست (retry فقط بعد از رد اعتبار کار می‌کند).")
            return
        try:
            approval.retry(run, store=store, idea_store=idea_store)
            self.send_message("✅ اسکریپت دوباره تولید و اعتبارسنجی شد.")
        except Exception as exc:  # noqa: BLE001
            self.send_message(f"❌ retry شکست خورد: {exc}")

    def _handle_miss_day(self) -> None:
        """FR-5: skip today's reel, release cards, flag day-missed."""
        from supervisor import approval
        store = DailyRunStore()
        idea_store = IdeaCardStore()
        date_str = now_tehran().date().isoformat()
        run = store.get_by_date(date_str)
        if not run:
            self.send_message("❌ اجرای امروز یافت نشد.")
            return
        approval.miss_day(run, store=store, idea_store=idea_store)
        self.send_message(
            "🚫 امروز لغو شد (miss-day).\n"
            f"{len(run.candidate_card_ids)} کارت به حالت unused بازگشتند."
        )

    def _handle_ack_post(self) -> None:
        """FR-12: confirm manual (Telegram) post was done."""
        from supervisor import approval
        store = DailyRunStore()
        idea_store = IdeaCardStore()
        date_str = now_tehran().date().isoformat()
        run = store.get_by_date(date_str)
        if not run:
            self.send_message("❌ اجرای امروز یافت نشد.")
            return
        if run.post_status != "manual":
            self.send_message("❌ این اجرا در حالت manual fallback نیست.")
            return
        approval.ack_post(run, store=store, idea_store=idea_store)
        self.send_message("✅ انتشار دستی تأیید شد. کارت انتخاب‌شده به used تبدیل گردید.")

    def _handle_resume(self, run_id: str) -> None:
        """FR-13: resume a non-terminal DailyRun from checkpoint."""
        store = DailyRunStore()
        try:
            result = resume_run(run_id, cfg=load_supervisor_config(), store=store)
            self.send_message(
                f"🔄 اجرا از چک‌پوینت ادامه یافت.\n"
                f"چک‌پوینت: {result.checkpoint}\n"
                f"وضعیت انتشار: {result.post_status}"
            )
        except KeyError:
            self.send_message(f"❌ اجرای {run_id} یافت نشد.")
        except Exception as exc:  # noqa: BLE001
            self.send_message(f"❌ resume شکست خورد: {exc}")

    def _handle_refresh_key(self, new_key: str) -> None:
        """R-5/R-6: rotate Buffer API key."""
        from app.config import config as mpt_config
        mpt_config.save_config({"supervisor": {"buffer_api_key": new_key}})
        self.send_message("🔑 کلید بافر بروزرسانی شد.")

    def run(self) -> None:
        """Start the long-poll loop."""
        self._running = True
        logger.info("Telegram bot started (long-poll)")
        while self._running:
            try:
                updates = self.get_updates()
                for update in updates:
                    self.offset = update["update_id"] + 1
                    self._handle_update(update)
            except Exception as exc:  # noqa: BLE001
                logger.error("Telegram bot loop error: {}", exc)
                time.sleep(5)

    def stop(self) -> None:
        self._running = False


def start_bot() -> None:
    """Entry point called from supervisor/__main__.py serve command."""
    cfg = load_supervisor_config()
    if not cfg.telegram_bot_token or not cfg.telegram_chat_id:
        logger.warning("Telegram bot token/chat_id not configured; bot not started")
        return

    bot = TelegramBot(
        BotConfig(
            bot_token=cfg.telegram_bot_token,
            chat_id=cfg.telegram_chat_id,
        )
    )
    try:
        bot.run()
    except KeyboardInterrupt:
        bot.stop()
        logger.info("Telegram bot stopped")


if __name__ == "__main__":
    start_bot()