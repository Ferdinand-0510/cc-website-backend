"""統一 API 回應格式 helper(對應 spec 第五節)。"""
from __future__ import annotations

from typing import Any

from flask import jsonify


def success(data: Any = None, message: str = "", status: int = 200):
    """成功回應:{"success": true, "data": ..., "message": ...}"""
    return jsonify({"success": True, "data": data, "message": message}), status


def error(code: str, message: str, status: int = 400):
    """錯誤回應:{"success": false, "error": {"code": ..., "message": ...}}"""
    return (
        jsonify(
            {
                "success": False,
                "error": {"code": code, "message": message},
            }
        ),
        status,
    )
