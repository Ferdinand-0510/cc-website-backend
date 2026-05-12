"""Blueprint 註冊中心。"""
from __future__ import annotations

from flask import Flask

from .admin import register_admin_blueprints
from .auth import bp as auth_bp
from .errors import register_error_handlers
from .events import bp as events_bp
from .faqs import bp as faqs_bp
from .health import bp as health_bp
from .payments import bp as payments_bp
from .registrations import bp as registrations_bp
from .vendors import bp as vendors_bp


def register_blueprints(app: Flask) -> None:
    """把所有 Blueprint 掛到 app 上,並註冊全域錯誤處理。"""
    # 公開 API
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(events_bp, url_prefix="/api")
    app.register_blueprint(registrations_bp, url_prefix="/api")
    app.register_blueprint(faqs_bp, url_prefix="/api")
    app.register_blueprint(vendors_bp, url_prefix="/api")
    app.register_blueprint(payments_bp, url_prefix="/api")

    # 管理者認證 + 後台 CRUD
    app.register_blueprint(auth_bp, url_prefix="/api")
    register_admin_blueprints(app)

    register_error_handlers(app)
