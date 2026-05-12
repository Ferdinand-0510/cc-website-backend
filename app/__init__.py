"""Flask 應用工廠:建立並設定 app 實例。"""
from __future__ import annotations

import os
import re
from pathlib import Path

from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from .config import get_config

# 全域擴充套件實例(在 create_app 中綁定到 app)
db = SQLAlchemy()
migrate = Migrate()


def create_app(
    config_name: str | None = None,
    config_overrides: dict | None = None,
) -> Flask:
    """建立 Flask app。

    Args:
        config_name: development / production
        config_overrides: dict 覆寫 config(測試常用,如 SQLALCHEMY_DATABASE_URI)
    """
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))
    if config_overrides:
        app.config.update(config_overrides)
        # 若 overrides 改了 DATABASE_URI,需再 resolve 一次絕對路徑
        from .config import _resolve_sqlite_uri
        app.config["SQLALCHEMY_DATABASE_URI"] = _resolve_sqlite_uri(
            app.config["SQLALCHEMY_DATABASE_URI"]
        )

    # 確保 SQLite 檔案目錄存在
    _ensure_sqlite_dir(app.config.get("SQLALCHEMY_DATABASE_URI", ""))

    # 註冊擴充套件
    db.init_app(app)
    migrate.init_app(app, db)
    cors_resource = {"origins": app.config["CORS_ORIGINS"]}
    if app.config.get("CORS_ORIGIN_REGEX"):
        cors_resource["origins"] = app.config["CORS_ORIGINS"] + [
            re.compile(app.config["CORS_ORIGIN_REGEX"])
        ]
    CORS(app, resources={r"/api/*": cors_resource, r"/healthz": cors_resource})

    # 載入所有 Models 讓 Flask-Migrate 能偵測
    with app.app_context():
        from . import models  # noqa: F401

    # 註冊 Blueprint 路由與全域錯誤處理
    from .routes import register_blueprints

    register_blueprints(app)

    # 註冊 CLI 自訂指令(如 flask create-admin)
    from .cli import register_commands

    register_commands(app)

    # Render health check：簡單字串 + DB ping，
    # 路徑刻意放在 /healthz 避開 /api 前綴，平台一眼看得到狀態。
    @app.get("/healthz")
    def healthz():
        from sqlalchemy import text

        try:
            db.session.execute(text("SELECT 1"))
            db_ok = True
        except Exception:  # noqa: BLE001 — health check 要回 503,不能 raise
            db_ok = False
        status_code = 200 if db_ok else 503
        return {"status": "ok" if db_ok else "degraded", "db": db_ok}, status_code

    return app


def _ensure_sqlite_dir(uri: str) -> None:
    """若使用 SQLite,自動建立 data 目錄。"""
    if uri.startswith("sqlite:///"):
        rel = uri.replace("sqlite:///", "")
        path = Path(rel)
        if not path.is_absolute():
            path = Path(os.getcwd()) / path
        path.parent.mkdir(parents=True, exist_ok=True)
