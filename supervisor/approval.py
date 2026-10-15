"""FR-005: script auto-validation gate (text only, via Telegram).

The video is built only after the operator's card pick + an auto-validated
Farsi script. The three operator commands drive the day's ``DailyRun`` state.
The Telegram transport that delivers the operator's text reply is FR-15's
(``supervisor/telegram_bot.py``); this module is the pure gate logic it calls,
so the state machine is testable today and transport-agnostic.

- ``retry``     -> regenerate the script + re-validate; re-enters the gate.
  May repeat until the script passes or the operator chooses ``miss-day``.
- ``miss-day``  -> no reel built; ``post_status "failed"``; all five candidate
  cards released to ``unused``; the day-missed alert path is reached.
- ``ack-post``  -> the operator confirmed a manual (Telegram) post after the
  Buffer fallback (FR-12): mark the picked card ``used`` + ``post_status
  "manual"`` terminal.

Every command sends Farsi text to the operator via an injectable ``send_fn``
(defaulting to ``telegram_client.send_message``). The LLM regeneration, stores,
and day-missed alert are all injectable seams so tests run offline.
"""

from __future__ import annotations

from typing import Callable, Optional

from loguru import logger

from supervisor import flow
from supervisor.store import (
    DailyRun,
    DailyRunStore,
    HookRotationStore,
    IdeaCardStore,
)

# Cap on operator-driven `retry` re-validations per day before `miss-day` is
# the only remaining choice (spec §6 C / FR-5).
MAX_RETRIES = 2

# Card-lifecycle + gate checkpoints (data model: idea_cards / daily_runs).
PICKED_CHECKPOINT = "cards_picked"
APPROVED_CHECKPOINT = "script_approved"


def _default_send() -> Callable[[str], dict]:
    from supervisor.telegram_client import send_message  # noqa: PLC0415 - transport seam

    return send_message


def resolve_run(
    store: Optional[DailyRunStore] = None,
    run_id: Optional[str] = None,
    date_tehran: Optional[str] = None,
) -> DailyRun:
    """Find the ``DailyRun`` to operate on: by ``run_id``, else today's run."""
    store = store or DailyRunStore()
    if run_id is not None:
        run = store.get_run(run_id)
        if run is None:
            raise KeyError(f"DailyRun not found: {run_id}")
        return run
    if date_tehran is None:
        date_tehran = flow.now_tehran().date().isoformat()
    run = store.get_by_date(date_tehran)
    if run is None:
        raise KeyError(f"no DailyRun for {date_tehran}")
    return run


def _fail_reason(run: DailyRun) -> str:
    flags = run.validation_flags or []
    return "; ".join(flags) if flags else "script failed TTS-ready validation"


# ---------------------------------------------------------------------------
# retry (FR-005 US3/AC4)
# ---------------------------------------------------------------------------


def retry(
    run: DailyRun,
    *,
    store: Optional[DailyRunStore] = None,
    idea_store: Optional[IdeaCardStore] = None,
    hook_store: Optional[HookRotationStore] = None,
    llm_fn: Optional[Callable[[str, str], str]] = None,
    send_fn: Optional[Callable[[str], dict]] = None,
    run_pipeline_fn: Optional[Callable[[DailyRun], None]] = None,
) -> DailyRun:
    """The operator's ``retry``: regenerate the script + re-validate.

    - Bumps ``operator_retry_count``; on pass the script stage auto-advances
      the checkpoint to ``script_approved`` and the media pipeline proceeds.
    - On failure the gate re-enters: ``validation_failed`` stays set with the
      new flags, and the operator is told the reason + ``retry``/``miss-day``.
    - At the ``MAX_RETRIES`` cap the operator is told to choose ``miss-day``.
    """
    store = store or DailyRunStore()
    idea_store = idea_store or IdeaCardStore()
    hook_store = hook_store or HookRotationStore()
    send_fn = send_fn or _default_send()

    if flow.checkpoint_index(run.checkpoint) >= flow.checkpoint_index(APPROVED_CHECKPOINT):
        logger.info("FR-5: run {} already auto-validated; retry is a no-op", run.run_id)
        return run

    if run.operator_retry_count >= MAX_RETRIES:
        logger.info("FR-5: run {} retry cap reached; refusing", run.run_id)
        send_fn(
            f"دوباره‌سازی {run.operator_retry_count} بار انجام شد؛ لطفاً miss-day بفرست "
            "تا کارت‌ها آزاد شوند و امروز ریل ساخته نشود."
        )
        return run

    card = idea_store.get_card(run.picked_card_id) if run.picked_card_id else None
    if card is None:
        logger.warning("FR-5: retry ignored for run {} (picked card not found)", run.run_id)
        send_fn("کارت انتخاب‌شده پیدا نشد؛ دوباره کارتی انتخاب کن.")
        return run

    # Clear the previous failure so the script stage regenerates from scratch.
    run.validation_failed = False
    run.validation_flags = []
    run.checkpoint = PICKED_CHECKPOINT
    run.last_error = None
    run.operator_retry_count += 1
    store.upsert_run(run)

    # Re-drive the script stage: it will regenerate + re-validate and either
    # auto-advance the gate (on pass) or re-enter it (on failure).
    if run_pipeline_fn is not None:
        run_pipeline_fn(run)
    else:
        _re_drive_script_stage(run, store, idea_store, hook_store, llm_fn, send_fn)

    if run.checkpoint == APPROVED_CHECKPOINT and not run.validation_failed:
        send_fn("تأیید شد؛ اسکریپت دوباره تولید و اعتبارسنجی شد؛ ساخت ریل خودکار آغاز می‌شود.")
    else:
        send_fn(
            f"⚠️ دوباره‌سازی باز هم ناموفق بود: {_fail_reason(run)}\n"
            "دو گزینه:\nretry — دوباره تلاش\nmiss-day — امروز ریل ساخته نمی‌شود"
        )
    return run


def _re_drive_script_stage(
    run: DailyRun,
    store: DailyRunStore,
    idea_store: IdeaCardStore,
    hook_store: HookRotationStore,
    llm_fn,
    send_fn,
) -> None:
    """Re-run just the FR-5 script stage against the run (offline seam)."""
    from supervisor.config import load_supervisor_config

    stage = flow.make_script_stage(
        load_supervisor_config(),
        store=store,
        idea_store=idea_store,
        hook_store=hook_store,
        llm_fn=llm_fn,
        send_fn=send_fn,
    )
    # A fresh attempt with no backoff: the FR-13 wrapper is not needed here.
    try:
        stage.run(run)
    except RuntimeError:
        # The stage re-entered the gate on failure (validation_failed is set).
        store.upsert_run(run)


# ---------------------------------------------------------------------------
# miss-day (FR-005 US3/AC5)
# ---------------------------------------------------------------------------


def miss_day(
    run: DailyRun,
    *,
    store: Optional[DailyRunStore] = None,
    idea_store: Optional[IdeaCardStore] = None,
    send_fn: Optional[Callable[[str], dict]] = None,
    alert_fn: Optional[Callable[[DailyRun], None]] = None,
) -> DailyRun:
    """The operator's ``miss-day``: do not build/post today's reel.

    - ``post_status "failed"`` + ``script_status "rejected"``.
    - All five candidate cards released back to ``unused`` (card lifecycle).
    - Reaches the day-missed alert path: ``alert_fn(run)`` fires when supplied
      (FR-13/FR-15 route the delivery); the operator also gets a Farsi note
      that no reel will be posted today.
    """
    store = store or DailyRunStore()
    idea_store = idea_store or IdeaCardStore()
    send_fn = send_fn or _default_send()

    run.script_status = "rejected"
    run.post_status = "failed"
    run.validation_failed = False
    run.validation_flags = []
    store.upsert_run(run)

    if run.candidate_card_ids and idea_store is not None:
        idea_store.release_to_unused(list(run.candidate_card_ids))
        logger.info(
            "FR-5: run {} miss-day; {} card(s) released to unused",
            run.run_id, len(run.candidate_card_ids),
        )

    # Operator-driven day miss: no reel today.
    send_fn("امروز ریل منتشر نمی‌شود؛ کارت‌ها آزاد شدند و دوباره پیشنهاد می‌شوند.")
    if alert_fn is not None:
        alert_fn(run)
    return run


# ---------------------------------------------------------------------------
# ack-post (FR-12 manual fallback confirmation, via FR-15)
# ---------------------------------------------------------------------------


def ack_post(
    run: DailyRun,
    *,
    store: Optional[DailyRunStore] = None,
    idea_store: Optional[IdeaCardStore] = None,
    send_fn: Optional[Callable[[str], dict]] = None,
) -> DailyRun:
    """The operator's ``ack-post``: confirm a manual (Telegram) post was done.

    Only valid on a run whose ``post_status`` is ``manual`` (the FR-12
    fallback fired). Marks the picked card ``used`` and advances the run to
    the terminal checkpoint so ``resume`` never re-posts it.
    """
    store = store or DailyRunStore()
    idea_store = idea_store or IdeaCardStore()
    send_fn = send_fn or _default_send()

    if run.post_status != "manual":
        logger.warning("FR-12: ack-post ignored for run {} (post_status={})",
                       run.run_id, run.post_status)
        send_fn("دستور ack-post فقط پس از ناموفق‌بودن انتشار خودکار و ارسال ریل به شما معتبر است.")
        return run

    if run.picked_card_id and idea_store is not None:
        idea_store.mark_used(run.picked_card_id)
    # Candidate-set lifecycle: release the 4 unpicked candidates to `unused`.
    unpicked = [c for c in run.candidate_card_ids if c != run.picked_card_id]
    if unpicked and idea_store is not None:
        idea_store.release_to_unused(unpicked)
    run.post_status = "manual"
    run.checkpoint = flow.TERMINAL_CHECKPOINT
    run.last_error = None
    store.upsert_run(run)
    logger.info("FR-12: run {} manual post confirmed; picked card -> used", run.run_id)
    send_fn("تأیید شد؛ ریل امروز به‌صورت دستی منتشر شد.")
    return run


# ---------------------------------------------------------------------------
# Command dispatch (what FR-15's long-poll bot calls on an operator reply)
# ---------------------------------------------------------------------------


def handle_command(
    command: str,
    run: DailyRun,
    *,
    store: Optional[DailyRunStore] = None,
    idea_store: Optional[IdeaCardStore] = None,
    hook_store: Optional[HookRotationStore] = None,
    llm_fn: Optional[Callable[[str, str], str]] = None,
    send_fn: Optional[Callable[[str], dict]] = None,
    alert_fn: Optional[Callable[[DailyRun], None]] = None,
) -> DailyRun:
    """Route an operator command word (``retry`` / ``miss-day`` / ``ack-post``)
    to its gate handler. Unknown commands get a Farsi help line and leave the
    run untouched."""
    key = (command or "").strip().lower()
    if key in ("retry", "retry-script", "دوباره‌سازی", "تلاش دوباره"):
        return retry(
            run, store=store, idea_store=idea_store, hook_store=hook_store,
            llm_fn=llm_fn, send_fn=send_fn,
        )
    if key in ("miss-day", "miss-day-today", "روز را از دست بده", "رد"):
        return miss_day(
            run, store=store, idea_store=idea_store, send_fn=send_fn, alert_fn=alert_fn
        )
    if key in ("ack-post", "تأیید انتشار", "post تأیید شد"):
        return ack_post(
            run, store=store, idea_store=idea_store, send_fn=send_fn
        )
    send_fn = send_fn or _default_send()
    send_fn("دستور نامعلوم. یکی را بفرست: retry / miss-day / ack-post")
    return run


__all__ = [
    "MAX_RETRIES",
    "PICKED_CHECKPOINT",
    "APPROVED_CHECKPOINT",
    "resolve_run",
    "retry",
    "miss_day",
    "ack_post",
    "handle_command",
]
