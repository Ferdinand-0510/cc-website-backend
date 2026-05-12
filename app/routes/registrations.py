"""活動報名路由。"""
from __future__ import annotations

from flask import Blueprint, request
from marshmallow import ValidationError

from app import db
from app.models import Event, Registration
from app.schemas import registration_create_schema, registration_schema
from app.services.email import schedule_registration_email
from app.utils.responses import error, success

bp = Blueprint("registrations", __name__)


@bp.post("/registrations")
def create_registration():
    """POST /api/registrations — 建立報名單。"""
    payload = request.get_json(silent=True)
    if payload is None:
        return error("INVALID_JSON", "請求內容必須為 JSON", status=400)

    # 1. 欄位驗證
    try:
        data = registration_create_schema.load(payload)
    except ValidationError as e:
        return error("VALIDATION_ERROR", _format_marshmallow_error(e), status=422)

    # 2. 確認活動存在且仍開放
    event = Event.query.filter_by(id=data["event_id"], is_active=True).first()
    if not event:
        return error(
            "EVENT_NOT_FOUND",
            f"找不到可報名的活動(id={data['event_id']})",
            status=404,
        )

    # 3. 公司戶必填統編檢查
    if data["invoice_type"] == "company" and not data.get("company_tax_id"):
        return error(
            "VALIDATION_ERROR",
            "公司戶請提供統一編號(companyTaxId)",
            status=422,
        )

    # 4. 名額檢查(以已確認 + 待付款計入)
    used = Registration.query.filter(
        Registration.event_id == event.id,
        Registration.status.in_(["pending", "paid"]),
    ).count()
    if used >= event.capacity:
        return error("EVENT_FULL", "本場活動已額滿", status=409)

    # 5. 寫入資料庫
    registration = Registration(**data, status="pending")
    db.session.add(registration)
    db.session.commit()

    # 6. 背景寄送確認信(失敗不會影響 201 回應)
    schedule_registration_email(registration.id)

    return success(
        registration_schema.dump(registration),
        message="報名成功,請依信件指示完成付款",
        status=201,
    )


def _format_marshmallow_error(err: ValidationError) -> str:
    """把 Marshmallow 的多欄錯誤壓成可讀字串。"""
    messages = err.messages
    if isinstance(messages, dict):
        parts = [f"{k}: {', '.join(v) if isinstance(v, list) else v}" for k, v in messages.items()]
        return "; ".join(parts)
    return str(messages)
