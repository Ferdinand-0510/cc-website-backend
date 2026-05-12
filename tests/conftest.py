"""pytest 共用 fixture。

設計重點:
- 每個 test 用獨立的 SQLite 暫存檔(完全隔離,無 cross-test 污染)
- 自動 stub 掉寄信背景 thread,避免測試嘗試 render template 或開連線
- factory-boy 的 sqlalchemy_session 在每個 test 重新綁定
"""
from __future__ import annotations

import pytest

from app import create_app, db as _db
from tests.factories import (
    AdminUserFactory,
    EventFactory,
    FaqFactory,
    VendorFactory,
)


@pytest.fixture
def app(tmp_path):
    """建立隔離的 Flask app instance,用 tmp 檔當 SQLite DB。"""
    db_file = tmp_path / "test.db"
    app = create_app(
        config_overrides={
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file.as_posix()}",
            "WTF_CSRF_ENABLED": False,
            "CORS_ORIGINS": ["http://localhost"],
        }
    )
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    """提供 SQLAlchemy session(綁定 factory)。"""
    # 把 factory-boy 的 session 綁到當下 app 的 session
    for f in (EventFactory, FaqFactory, VendorFactory, AdminUserFactory):
        f._meta.sqlalchemy_session = _db.session
    return _db


@pytest.fixture(autouse=True)
def _stub_email(monkeypatch):
    """所有測試自動停用寄信,避免 render template / 開 thread。"""
    monkeypatch.setattr(
        "app.routes.registrations.schedule_registration_email",
        lambda *args, **kwargs: None,
    )


# ─────────── Sample 資料 fixture ───────────

@pytest.fixture
def sample_event(db):
    return EventFactory()


@pytest.fixture
def sample_events(db):
    """建立 3 筆活動,涵蓋 workshop / seminar / live tag。"""
    return [
        EventFactory(slug="evt-workshop", tag="workshop", tag_label="工作坊"),
        EventFactory(slug="evt-seminar", tag="seminar", tag_label="論壇", price=1500),
        EventFactory(slug="evt-live", tag="live", tag_label="直播", price=0),
    ]


@pytest.fixture
def sample_faqs(db):
    return [FaqFactory() for _ in range(3)]


@pytest.fixture
def sample_vendors(db):
    return [
        VendorFactory(name="券商 A", category="BROKER"),
        VendorFactory(name="資料 B", category="DATA"),
    ]
