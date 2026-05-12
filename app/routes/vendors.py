"""合作夥伴路由。"""
from __future__ import annotations

from flask import Blueprint, request

from app.models import Vendor
from app.schemas import vendors_schema
from app.utils.responses import success

bp = Blueprint("vendors", __name__)


@bp.get("/vendors")
def list_vendors():
    """GET /api/vendors?category=BROKER — 取得合作夥伴列表。"""
    category = request.args.get("category")
    query = Vendor.query.filter_by(is_active=True)
    if category:
        query = query.filter_by(category=category.upper())
    vendors = query.order_by(Vendor.sort_order.asc(), Vendor.id.asc()).all()
    return success(vendors_schema.dump(vendors))
