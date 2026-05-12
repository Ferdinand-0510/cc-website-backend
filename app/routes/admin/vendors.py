"""Admin vendors CRUD。"""
from __future__ import annotations

from flask import Blueprint, request

from app import db
from app.models import Vendor
from app.utils.jwt_required import admin_required
from app.utils.responses import error, success

bp = Blueprint("admin_vendors", __name__)


def _serialize(v: Vendor) -> dict:
    return {
        "id": v.id,
        "name": v.name,
        "category": v.category,
        "description": v.description,
        "logo": v.logo,
        "website": v.website,
        "sortOrder": v.sort_order,
        "isActive": v.is_active,
        "createdAt": v.created_at.isoformat() if v.created_at else None,
    }


def _parse_payload(payload: dict) -> dict | tuple:
    required = ["name", "category", "description"]
    missing = [k for k in required if not payload.get(k)]
    if missing:
        return None, error(
            "VALIDATION_ERROR", f"必填欄位缺失: {', '.join(missing)}", status=422
        )
    return {
        "name": payload["name"].strip(),
        "category": payload["category"].strip().upper(),
        "description": payload["description"].strip(),
        "logo": (payload.get("logo") or "").strip() or None,
        "website": (payload.get("website") or "").strip() or None,
        "sort_order": int(payload.get("sortOrder") or 0),
        "is_active": bool(payload.get("isActive", True)),
    }, None


@bp.get("/vendors")
@admin_required()
def list_vendors():
    page = max(int(request.args.get("page", 1)), 1)
    size = min(max(int(request.args.get("size", 50)), 1), 100)

    query = Vendor.query.order_by(Vendor.sort_order.asc(), Vendor.id.asc())
    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()

    return success(
        {"items": [_serialize(v) for v in items], "page": page, "size": size, "total": total}
    )


@bp.get("/vendors/<int:vendor_id>")
@admin_required()
def get_vendor(vendor_id: int):
    v = db.session.get(Vendor, vendor_id)
    if not v:
        return error("NOT_FOUND", "找不到夥伴", status=404)
    return success(_serialize(v))


@bp.post("/vendors")
@admin_required()
def create_vendor():
    payload = request.get_json(silent=True) or {}
    data, err = _parse_payload(payload)
    if err:
        return err
    vendor = Vendor(**data)
    db.session.add(vendor)
    db.session.commit()
    return success(_serialize(vendor), message="夥伴已建立", status=201)


@bp.put("/vendors/<int:vendor_id>")
@admin_required()
def update_vendor(vendor_id: int):
    vendor = db.session.get(Vendor, vendor_id)
    if not vendor:
        return error("NOT_FOUND", "找不到夥伴", status=404)
    payload = request.get_json(silent=True) or {}
    data, err = _parse_payload(payload)
    if err:
        return err
    for k, v in data.items():
        setattr(vendor, k, v)
    db.session.commit()
    return success(_serialize(vendor), message="夥伴已更新")


@bp.delete("/vendors/<int:vendor_id>")
@admin_required(allow_editor=False)
def delete_vendor(vendor_id: int):
    vendor = db.session.get(Vendor, vendor_id)
    if not vendor:
        return error("NOT_FOUND", "找不到夥伴", status=404)
    db.session.delete(vendor)
    db.session.commit()
    return success(None, message="夥伴已刪除")
