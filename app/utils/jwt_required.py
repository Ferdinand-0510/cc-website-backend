"""@admin_required decorator:從 Authorization: Bearer 解 token、檢查角色。"""
from __future__ import annotations

from functools import wraps
from typing import Callable

import jwt
from flask import g, request

from app import db
from app.models import AdminUser
from app.utils.jwt_helper import decode_token
from app.utils.responses import error


def admin_required(*, allow_editor: bool = True) -> Callable:
    """檢查 JWT 並注入 g.current_user。

    Args:
        allow_editor: 若 False 表示此 endpoint 僅允許 role=admin(editor 會被 403)
    """

    def decorator(view_func: Callable) -> Callable:
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return error("UNAUTHORIZED", "缺少 Authorization Bearer token", status=401)

            token = auth_header[7:].strip()
            if not token:
                return error("UNAUTHORIZED", "token 為空", status=401)

            try:
                payload = decode_token(token)
            except jwt.ExpiredSignatureError:
                return error("TOKEN_EXPIRED", "token 已過期,請使用 refresh token", status=401)
            except jwt.InvalidTokenError:
                return error("INVALID_TOKEN", "token 無效", status=401)

            if payload.get("type") != "access":
                return error("INVALID_TOKEN", "需要 access token", status=401)

            user_id = payload.get("sub")
            user = db.session.get(AdminUser, int(user_id)) if user_id else None
            if not user or not user.is_active:
                return error("UNAUTHORIZED", "帳號不存在或已停用", status=401)

            if not allow_editor and user.role != "admin":
                return error("FORBIDDEN", "此操作僅 admin 角色可執行", status=403)

            g.current_user = user
            return view_func(*args, **kwargs)

        return wrapper

    return decorator
