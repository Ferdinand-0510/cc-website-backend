"""Admin 子 blueprint 註冊中心。"""
from __future__ import annotations

from flask import Flask

from .events import bp as events_bp
from .faqs import bp as faqs_bp
from .registrations import bp as registrations_bp
from .stats import bp as stats_bp
from .vendors import bp as vendors_bp


def register_admin_blueprints(app: Flask) -> None:
    """掛上所有 /api/admin/* 路由。"""
    app.register_blueprint(stats_bp, url_prefix="/api/admin")
    app.register_blueprint(events_bp, url_prefix="/api/admin")
    app.register_blueprint(faqs_bp, url_prefix="/api/admin")
    app.register_blueprint(vendors_bp, url_prefix="/api/admin")
    app.register_blueprint(registrations_bp, url_prefix="/api/admin")
