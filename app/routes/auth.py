"""管理者認證路由。"""
from __future__ import annotations

from datetime import datetime

import jwt
from flask import Blueprint, g, request

from app import db
from app.models import AdminUser
from app.utils.jwt_helper import decode_token, encode_access_token, encode_refresh_token
from app.utils.jwt_required import admin_required
from app.utils.responses import error, success

bp = Blueprint("auth", __name__)


@bp.post("/admin/auth/login")
def login():
    """email + password → access + refresh token。"""
    payload = request.get_json(silent=True) or {}
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""

    if not email or not password:
        return error("VALIDATION_ERROR", "email 與 password 必填", status=422)

    user = AdminUser.query.filter_by(email=email).first()
    # 用統一錯誤訊息,避免讓使用者推測哪個欄位錯
    if not user or not user.is_active or not user.check_password(password):
        return error("INVALID_CREDENTIALS", "登入失敗:帳號或密碼錯誤", status=401)

    user.last_login_at = datetime.utcnow()
    db.session.commit()

    return success(
        {
            "accessToken": encode_access_token(user.id, user.role),
            "refreshToken": encode_refresh_token(user.id),
            "user": _serialize_user(user),
        }
    )


@bp.post("/admin/auth/refresh")
def refresh():
    """用 refresh token 換新的 access token(以及 rotation 過的 refresh token)。"""
    payload = request.get_json(silent=True) or {}
    token = payload.get("refreshToken") or ""

    if not token:
        return error("VALIDATION_ERROR", "refreshToken 必填", status=422)

    try:
        data = decode_token(token)
    except jwt.ExpiredSignatureError:
        return error("REFRESH_EXPIRED", "refresh token 已過期,請重新登入", status=401)
    except jwt.InvalidTokenError:
        return error("INVALID_TOKEN", "refresh token 無效", status=401)

    if data.get("type") != "refresh":
        return error("INVALID_TOKEN", "需要 refresh token", status=401)

    user_id = data.get("sub")
    user = db.session.get(AdminUser, int(user_id)) if user_id else None
    if not user or not user.is_active:
        return error("UNAUTHORIZED", "帳號不存在或已停用", status=401)

    return success(
        {
            "accessToken": encode_access_token(user.id, user.role),
            "refreshToken": encode_refresh_token(user.id),
        }
    )


@bp.get("/admin/auth/me")
@admin_required()
def me():
    """回傳目前登入的管理者資訊。"""
    return success(_serialize_user(g.current_user))


def _serialize_user(user: AdminUser) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "role": user.role,
        "isActive": user.is_active,
        "lastLoginAt": user.last_login_at.isoformat() if user.last_login_at else None,
    }
