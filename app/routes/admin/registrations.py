"""Admin registrations:列表 + 狀態變更。報名單不能新建,只能由前台流程產生。"""
from __future__ import annotations

from flask import Blueprint, request

from app import db
from app.models import Event, Registration
from app.utils.jwt_required import admin_required
from app.utils.responses import error, success

bp = Blueprint("admin_registrations", __name__)

ALLOWED_STATUS = {"pending", "paid", "canceled"}


def _serialize(r: Registration, event: Event | None = None) -> dict:
    ev = event or r.event
    return {
        "id": r.id,
        "eventId": r.event_id,
        "eventTitle": ev.title if ev else None,
        "eventDate": ev.date.isoformat() if ev and ev.date else None,
        "name": r.name,
        "email": r.email,
        "phone": r.phone,
        "note": r.note,
        "invoiceType": r.invoice_type,
        "companyTaxId": r.company_tax_id,
        "status": r.status,
        "createdAt": r.created_at.isoformat() if r.created_at else None,
    }


@bp.get("/registrations")
@admin_required()
def list_registrations():
    page = max(int(request.args.get("page", 1)), 1)
    size = min(max(int(request.args.get("size", 20)), 1), 100)
    event_id = request.args.get("eventId")
    status_filter = request.args.get("status")

    query = Registration.query.join(Event).order_by(Registration.created_at.desc())
    if event_id:
        try:
            query = query.filter(Registration.event_id == int(event_id))
        except ValueError:
            return error("INVALID_PARAM", "eventId 必須是整數", status=400)
    if status_filter:
        if status_filter not in ALLOWED_STATUS:
            return error(
                "INVALID_PARAM",
                f"status 必須是 {' / '.join(sorted(ALLOWED_STATUS))}",
                status=400,
            )
        query = query.filter(Registration.status == status_filter)

    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()

    return success(
        {
            "items": [_serialize(r) for r in items],
            "page": page,
            "size": size,
            "total": total,
        }
    )


@bp.get("/registrations/<int:reg_id>")
@admin_required()
def get_registration(reg_id: int):
    r = db.session.get(Registration, reg_id)
    if not r:
        return error("NOT_FOUND", "找不到報名", status=404)
    return success(_serialize(r))


@bp.patch("/registrations/<int:reg_id>")
@admin_required()
def update_status(reg_id: int):
    """支援更新 status(pending / paid / canceled)。"""
    r = db.session.get(Registration, reg_id)
    if not r:
        return error("NOT_FOUND", "找不到報名", status=404)

    payload = request.get_json(silent=True) or {}
    new_status = payload.get("status")
    if not new_status or new_status not in ALLOWED_STATUS:
        return error(
            "VALIDATION_ERROR",
            f"status 必須是 {' / '.join(sorted(ALLOWED_STATUS))}",
            status=422,
        )

    r.status = new_status
    db.session.commit()
    return success(_serialize(r), message="狀態已更新")
