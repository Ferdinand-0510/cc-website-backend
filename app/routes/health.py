"""健康檢查路由：用於前端骨架階段驗證 Hello World 串通。"""
from __future__ import annotations

from flask import Blueprint, jsonify

bp = Blueprint("health", __name__)


@bp.get("/health")
def health():
    """回傳服務健康狀態，使用全站統一的回應格式。"""
    return jsonify(
        {
            "success": True,
            "data": {
                "status": "ok",
                "service": "cc-website-api",
                "message": "Hello from Flask",
            },
            "message": "",
        }
    )
