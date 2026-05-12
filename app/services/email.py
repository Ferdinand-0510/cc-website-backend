"""Email 通知服務:用 Resend 寄信,失敗時 log 但不丟例外。"""
from __future__ import annotations

import logging
import os
import threading

from flask import Flask, current_app, render_template

# resend 套件不一定有裝(也許使用者只想跑 console 模式),所以延後 import
try:
    import resend as _resend
    _HAS_RESEND = True
except ImportError:
    _resend = None
    _HAS_RESEND = False

logger = logging.getLogger(__name__)


def schedule_registration_email(registration_id: int) -> None:
    """從 Flask request 中呼叫:把寄信工作丟到背景 thread,不阻塞 HTTP 回應。

    需要在還持有 app context 的地方呼叫(例如 route 處理函式內)。
    """
    app = current_app._get_current_object()  # 拿真正的 app instance(非 LocalProxy)
    thread = threading.Thread(
        target=_send_in_app_context,
        args=(app, registration_id),
        daemon=True,
    )
    thread.start()


def _send_in_app_context(app: Flask, registration_id: int) -> None:
    """背景執行緒入口:建立自己的 app context 後重新查 DB,避免 session 跨 thread。"""
    with app.app_context():
        from app import db  # 延後 import 避開 circular
        from app.models import Registration

        registration = db.session.get(Registration, registration_id)
        if not registration:
            logger.warning("schedule_registration_email: registration_id=%s 不存在", registration_id)
            return
        send_registration_confirmation(registration, registration.event)


def send_registration_confirmation(registration, event) -> None:
    """寄送報名確認信。所有錯誤都被 swallow 並 log,主流程不受影響。"""
    try:
        html = render_template(
            "emails/registration.html",
            registration=registration,
            event=event,
        )
        subject = f"【報名確認】{event.title}"

        api_key = os.getenv("RESEND_API_KEY", "").strip()
        from_email = os.getenv("FROM_EMAIL", "").strip() or "onboarding@resend.dev"

        if not api_key:
            _print_to_console(
                to=registration.email,
                sender=from_email,
                subject=subject,
                html=html,
                reason="RESEND_API_KEY 未設定",
            )
            return

        if not _HAS_RESEND:
            logger.warning("resend 套件未安裝,跳過寄信。請 pip install resend")
            _print_to_console(
                to=registration.email,
                sender=from_email,
                subject=subject,
                html=html,
                reason="resend 套件未安裝",
            )
            return

        _resend.api_key = api_key
        params = {
            "from": from_email,
            "to": [registration.email],
            "subject": subject,
            "html": html,
        }
        result = _resend.Emails.send(params)
        logger.info(
            "Resend email sent: id=%s to=%s subject=%s",
            (result or {}).get("id"),
            registration.email,
            subject,
        )
    except Exception:
        # 寄信失敗不影響報名成立
        logger.warning(
            "send_registration_confirmation 失敗 registration_id=%s",
            getattr(registration, "id", None),
            exc_info=True,
        )


def _print_to_console(*, to: str, sender: str, subject: str, html: str, reason: str) -> None:
    """開發模式 fallback:把 email 內容印到 console。"""
    bar = "=" * 64
    print(f"\n{bar}")
    print(f"📧 [DEV MODE] Email 未實際寄出 — 原因:{reason}")
    print(bar)
    print(f"From   : {sender}")
    print(f"To     : {to}")
    print(f"Subject: {subject}")
    print("-" * 64)
    print(html)
    print(f"{bar}\n")
