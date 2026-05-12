"""應用設定:從環境變數讀取,方便切換 SQLite / Postgres。"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# 載入 backend/.env
BACKEND_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_ROOT / ".env")


def _resolve_sqlite_uri(uri: str) -> str:
    """把相對 SQLite 路徑轉為絕對路徑(URL-safe forward-slash 格式)。

    Why: Windows + 中文路徑 + 相對 URI 會讓 sqlite3 底層 C driver
    在 open() 時失敗(unable to open database file)。改用 backend
    目錄為基準的絕對路徑、並用 forward-slash 格式可徹底避免。
    """
    if uri.startswith("sqlite:///") and not uri.startswith("sqlite:////"):
        rel = uri[len("sqlite:///"):]
        abs_path = (BACKEND_ROOT / rel).resolve()
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{abs_path.as_posix()}"
    return uri


_DATABASE_URI = _resolve_sqlite_uri(
    os.getenv("DATABASE_URL", "sqlite:///data/app.db")
)


class BaseConfig:
    """共用設定。"""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_DATABASE_URI = _DATABASE_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_AS_ASCII = False  # 確保中文不被 escape

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]

    # Vercel Preview 子網域：每個 PR / branch 都會產生一個動態網址，
    # 例如 https://cc-website-frontend-git-feature-foo.vercel.app。
    # 用 regex 一次允許整組，比手動列舉乾淨。
    # 預設值放空字串代表不啟用 regex 比對，要用就在環境變數設成例如：
    #   CORS_ORIGIN_REGEX=^https://([a-z0-9-]+\.)?yourproject\.vercel\.app$
    CORS_ORIGIN_REGEX = os.getenv("CORS_ORIGIN_REGEX", "")

    # 對外可被 ECPay / 前端打到的 URL(部署時改為真實網域;本機開發需要 ngrok)
    PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "http://localhost:5000")
    PUBLIC_FRONTEND_URL = os.getenv("PUBLIC_FRONTEND_URL", "http://localhost:5173")


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class ProductionConfig(BaseConfig):
    DEBUG = False


_CONFIGS = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}


def get_config(name: str | None = None) -> type[BaseConfig]:
    """根據環境變數或參數回傳設定類別。"""
    name = name or os.getenv("FLASK_ENV", "development")
    return _CONFIGS.get(name, DevelopmentConfig)
