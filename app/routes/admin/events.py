"""Admin events CRUD。"""
from __future__ import annotations

from datetime import date, datetime

from flask import Blueprint, request

from app import db
from app.models import Event
from app.utils.jwt_required import admin_required
from app.utils.responses import error, success

bp = Blueprint("admin_events", __name__)


def _serialize(event: Event) -> dict:
    return {
        "id": event.id,
        "slug": event.slug,
        "title": event.title,
        "excerpt": event.excerpt,
        "description": event.description,
        "date": event.date.isoformat() if event.date else None,
        "location": event.location,
        "cover": event.cover,
        "tag": event.tag,
        "tagLabel": event.tag_label,
        "capacity": event.capacity,
        "price": event.price,
        "isActive": event.is_active,
        "usedSeats": event.used_seats,
        "createdAt": event.created_at.isoformat() if event.created_at else None,
    }


def _parse_event_payload(payload: dict) -> dict | tuple:
    """把前端 camelCase + 字串日期轉成 Model 欄位;回 dict 或 (None, error_response)。"""
    required = ["slug", "title", "excerpt", "date", "location", "tag", "tagLabel"]
    missing = [k for k in required if not payload.get(k)]
    if missing:
        return None, error(
            "VALIDATION_ERROR", f"必填欄位缺失: {', '.join(missing)}", status=422
        )

    try:
        event_date = date.fromisoformat(payload["date"])
    except (ValueError, TypeError):
        return None, error("VALIDATION_ERROR", "date 格式應為 YYYY-MM-DD", status=422)

    data = {
        "slug": payload["slug"].strip(),
        "title": payload["title"].strip(),
        "excerpt": payload["excerpt"].strip(),
        "description": (payload.get("description") or "").strip() or None,
        "date": event_date,
        "location": payload["location"].strip(),
        "cover": (payload.get("cover") or "").strip() or None,
        "tag": payload["tag"].strip(),
        "tag_label": payload["tagLabel"].strip(),
        "capacity": int(payload.get("capacity") or 50),
        "price": int(payload.get("price") or 0),
        "is_active": bool(payload.get("isActive", True)),
    }
    return data, None


@bp.get("/events")
@admin_required()
def list_events():
    page = max(int(request.args.get("page", 1)), 1)
    size = min(max(int(request.args.get("size", 20)), 1), 100)

    query = Event.query.order_by(Event.created_at.desc())
    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()

    return success(
        {
            "items": [_serialize(e) for e in items],
            "page": page,
            "size": size,
            "total": total,
        }
    )


@bp.get("/events/<int:event_id>")
@admin_required()
def get_event(event_id: int):
    event = db.session.get(Event, event_id)
    if not event:
        return error("NOT_FOUND", "找不到活動", status=404)
    return success(_serialize(event))


@bp.post("/events")
@admin_required()
def create_event():
    payload = request.get_json(silent=True) or {}
    data, err = _parse_event_payload(payload)
    if err:
        return err

    if Event.query.filter_by(slug=data["slug"]).first():
        return error("DUPLICATE_SLUG", "slug 已存在,請改用其他值", status=409)

    event = Event(**data)
    db.session.add(event)
    db.session.commit()
    return success(_serialize(event), message="活動已建立", status=201)


@bp.put("/events/<int:event_id>")
@admin_required()
def update_event(event_id: int):
    event = db.session.get(Event, event_id)
    if not event:
        return error("NOT_FOUND", "找不到活動", status=404)

    payload = request.get_json(silent=True) or {}
    data, err = _parse_event_payload(payload)
    if err:
        return err

    # 檢查 slug 重複(不算自己)
    dup = Event.query.filter(
        Event.slug == data["slug"], Event.id != event_id
    ).first()
    if dup:
        return error("DUPLICATE_SLUG", "slug 已被其他活動使用", status=409)

    for k, v in data.items():
        setattr(event, k, v)
    event.updated_at = datetime.utcnow()
    db.session.commit()
    return success(_serialize(event), message="活動已更新")


@bp.delete("/events/<int:event_id>")
@admin_required(allow_editor=False)
def delete_event(event_id: int):
    event = db.session.get(Event, event_id)
    if not event:
        return error("NOT_FOUND", "找不到活動", status=404)

    db.session.delete(event)
    db.session.commit()
    return success(None, message="活動已刪除")
