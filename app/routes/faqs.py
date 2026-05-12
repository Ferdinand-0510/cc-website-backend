"""FAQ 路由。"""
from __future__ import annotations

from flask import Blueprint

from app.models import Faq
from app.schemas import faqs_schema
from app.utils.responses import success

bp = Blueprint("faqs", __name__)


@bp.get("/faqs")
def list_faqs():
    """GET /api/faqs — 依 sort_order 排序取得啟用中的 FAQ。"""
    faqs = (
        Faq.query.filter_by(is_active=True)
        .order_by(Faq.sort_order.asc(), Faq.id.asc())
        .all()
    )
    return success(faqs_schema.dump(faqs))
