"""活動相關路由:列表 / 詳情。"""
from __future__ import annotations

from flask import Blueprint, request

from app.models import Event
from app.schemas import event_schema, events_schema
from app.utils.responses import error, success

bp = Blueprint("events", __name__)


@bp.get("/events")
def list_events():
    """GET /api/events?tag=workshop&limit=10 — 取得活動列表。"""
    tag = request.args.get("tag")
    try:
        limit = int(request.args.get("limit", 50))
    except ValueError:
        return error("INVALID_PARAM", "limit 必須是整數", status=400)

    query = Event.query.filter_by(is_active=True)
    if tag:
        query = query.filter_by(tag=tag)

    events = query.order_by(Event.date.asc()).limit(limit).all()
    return success(events_schema.dump(events))


@bp.get("/events/<int:event_id>")
def get_event(event_id: int):
    """GET /api/events/<id> — 取得單一活動詳情。"""
    event = Event.query.filter_by(id=event_id, is_active=True).first()
    if not event:
        return error("EVENT_NOT_FOUND", f"找不到 id={event_id} 的活動", status=404)
    return success(event_schema.dump(event))


@bp.get("/events/by-slug/<slug>")
def get_event_by_slug(slug: str):
    """GET /api/events/by-slug/<slug> — SEO 友善的 slug 查詢入口。"""
    event = Event.query.filter_by(slug=slug, is_active=True).first()
    if not event:
        return error("EVENT_NOT_FOUND", f"找不到 slug={slug} 的活動", status=404)
    return success(event_schema.dump(event))
