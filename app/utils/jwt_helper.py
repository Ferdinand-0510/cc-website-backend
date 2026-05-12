"""JWT 編碼 / 解碼 helper。"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt

ACCESS_TOKEN_TTL = timedelta(hours=1)
REFRESH_TOKEN_TTL = timedelta(days=7)
ALGORITHM = "HS256"


def _secret() -> str:
    """JWT 簽章金鑰:優先用 JWT_SECRET_KEY,其次 SECRET_KEY,最後 fallback。"""
    return (
        os.getenv("JWT_SECRET_KEY")
        or os.getenv("SECRET_KEY")
        or "dev-secret-key"
    )


def encode_access_token(user_id: int, role: str) -> str:
    """簽 access token(短時效,api 認證用)。"""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "type": "access",
        "iat": now,
        "exp": now + ACCESS_TOKEN_TTL,
    }
    return jwt.encode(payload, _secret(), algorithm=ALGORITHM)


def encode_refresh_token(user_id: int) -> str:
    """簽 refresh token(長時效,僅用於換新 access token)。"""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "type": "refresh",
        "iat": now,
        "exp": now + REFRESH_TOKEN_TTL,
    }
    return jwt.encode(payload, _secret(), algorithm=ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    """解 JWT 並驗章 / 驗過期。失敗時拋 jwt 的子類例外。"""
    return jwt.decode(token, _secret(), algorithms=[ALGORITHM])
