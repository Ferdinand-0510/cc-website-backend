"""Admin dashboard 統計。"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from flask import Blueprint
from sqlalchemy import func

from app import db
from app.models import Event, Registration
from app.utils.jwt_required import admin_required
from app.utils.responses import success

bp = Blueprint("admin_stats", __name__)


@bp.get("/stats")
@admin_required()
def stats():
    """Dashboard 用:今日報名 / 總報名 / 已付款 / 名額使用率 / 最近 10 筆。"""
    today = date.today()
    today_start = datetime(today.year, today.month, today.day)
    tomorrow_start = today_start + timedelta(days=1)

    today_count = Registration.query.filter(
        Registration.created_at >= today_start,
        Registration.created_at < tomorrow_start,
    ).count()
    total_count = Registration.query.count()
    paid_count = Registration.query.filter_by(status="paid").count()

    # 名額使用率:所有 active events 的 (used / capacity) 平均
    capacity_sum = (
        db.session.query(func.coalesce(func.sum(Event.capacity), 0))
        .filter(Event.is_active == True)  # noqa: E712
        .scalar()
        or 0
    )
    # 用 in 來計算 used(pending / paid 都算占用)
    used_count = Registration.query.filter(
        Registration.status.in_(["pending", "paid"]),
        Registration.event.has(Event.is_active == True),  # noqa: E712
    ).count()
    capacity_usage = (used_count / capacity_sum) if capacity_sum > 0 else 0.0

    # 最近 10 筆報名
    recent = (
        Registration.query.order_by(Registration.created_at.desc())
        .limit(10)
        .all()
    )
    recent_list = [
        {
            "id": r.id,
            "name": r.name,
            "email": r.email,
            "eventTitle": r.event.title if r.event else None,
            "status": r.status,
            "createdAt": r.created_at.isoformat() if r.created_at else None,
        }
        for r in recent
    ]

    return success(
        {
            "todayRegistrations": today_count,
            "totalRegistrations": total_count,
            "paidRegistrations": paid_count,
            "totalEvents": Event.query.filter_by(is_active=True).count(),
            "capacityUsage": round(capacity_usage, 4),
            "recentRegistrations": recent_list,
        }
    )
