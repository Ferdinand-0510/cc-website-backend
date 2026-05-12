"""Admin faqs CRUD。"""
from __future__ import annotations

from flask import Blueprint, request

from app import db
from app.models import Faq
from app.utils.jwt_required import admin_required
from app.utils.responses import error, success

bp = Blueprint("admin_faqs", __name__)


def _serialize(faq: Faq) -> dict:
    return {
        "id": faq.id,
        "question": faq.question,
        "answer": faq.answer,
        "sortOrder": faq.sort_order,
        "isActive": faq.is_active,
        "createdAt": faq.created_at.isoformat() if faq.created_at else None,
    }


def _parse_payload(payload: dict) -> dict | tuple:
    if not payload.get("question") or not payload.get("answer"):
        return None, error(
            "VALIDATION_ERROR", "question / answer 為必填", status=422
        )
    return {
        "question": payload["question"].strip(),
        "answer": payload["answer"].strip(),
        "sort_order": int(payload.get("sortOrder") or 0),
        "is_active": bool(payload.get("isActive", True)),
    }, None


@bp.get("/faqs")
@admin_required()
def list_faqs():
    page = max(int(request.args.get("page", 1)), 1)
    size = min(max(int(request.args.get("size", 50)), 1), 100)

    query = Faq.query.order_by(Faq.sort_order.asc(), Faq.id.asc())
    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()

    return success(
        {"items": [_serialize(f) for f in items], "page": page, "size": size, "total": total}
    )


@bp.get("/faqs/<int:faq_id>")
@admin_required()
def get_faq(faq_id: int):
    faq = db.session.get(Faq, faq_id)
    if not faq:
        return error("NOT_FOUND", "找不到 FAQ", status=404)
    return success(_serialize(faq))


@bp.post("/faqs")
@admin_required()
def create_faq():
    payload = request.get_json(silent=True) or {}
    data, err = _parse_payload(payload)
    if err:
        return err
    faq = Faq(**data)
    db.session.add(faq)
    db.session.commit()
    return success(_serialize(faq), message="FAQ 已建立", status=201)


@bp.put("/faqs/<int:faq_id>")
@admin_required()
def update_faq(faq_id: int):
    faq = db.session.get(Faq, faq_id)
    if not faq:
        return error("NOT_FOUND", "找不到 FAQ", status=404)
    payload = request.get_json(silent=True) or {}
    data, err = _parse_payload(payload)
    if err:
        return err
    for k, v in data.items():
        setattr(faq, k, v)
    db.session.commit()
    return success(_serialize(faq), message="FAQ 已更新")


@bp.delete("/faqs/<int:faq_id>")
@admin_required(allow_editor=False)
def delete_faq(faq_id: int):
    faq = db.session.get(Faq, faq_id)
    if not faq:
        return error("NOT_FOUND", "找不到 FAQ", status=404)
    db.session.delete(faq)
    db.session.commit()
    return success(None, message="FAQ 已刪除")
