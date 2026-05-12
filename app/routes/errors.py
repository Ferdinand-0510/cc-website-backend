"""全域錯誤處理:把 404 / 405 / 500 統一成 spec 的錯誤格式。"""
from __future__ import annotations

from flask import Flask
from werkzeug.exceptions import HTTPException

from app.utils.responses import error


def register_error_handlers(app: Flask) -> None:
    """掛上全域 HTTP error handler。"""

    @app.errorhandler(404)
    def _not_found(_e):
        return error("NOT_FOUND", "找不到路由", status=404)

    @app.errorhandler(405)
    def _method_not_allowed(_e):
        return error("METHOD_NOT_ALLOWED", "不支援的 HTTP 方法", status=405)

    @app.errorhandler(HTTPException)
    def _http_exception(e: HTTPException):
        return error(
            e.name.replace(" ", "_").upper(),
            e.description or "未預期的 HTTP 錯誤",
            status=e.code or 500,
        )

    @app.errorhandler(Exception)
    def _unhandled(e: Exception):
        # 開發模式仍丟出讓 Flask 印 traceback
        if app.config.get("DEBUG"):
            raise e
        return error("INTERNAL_ERROR", "伺服器內部錯誤", status=500)
