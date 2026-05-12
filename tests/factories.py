"""factory-boy 工廠類別:用來在測試中快速建立 model 實例。

每個工廠在 conftest 內會把 sqlalchemy_session 設成當下 test 的 session。
"""
from __future__ import annotations

from datetime import date

import factory
from factory.alchemy import SQLAlchemyModelFactory

from app.models import AdminUser, Event, Faq, Vendor


class _Base(SQLAlchemyModelFactory):
    class Meta:
        abstract = True
        sqlalchemy_session_persistence = "commit"


class EventFactory(_Base):
    class Meta:
        model = Event

    slug = factory.Sequence(lambda n: f"event-{n}")
    title = factory.Sequence(lambda n: f"活動 {n}")
    excerpt = "活動摘要"
    description = "活動詳細介紹"
    date = date(2026, 12, 31)
    location = "台北・南港"
    cover = "https://placehold.co/800x600"
    tag = "workshop"
    tag_label = "工作坊"
    capacity = 50
    price = 1000
    is_active = True


class FaqFactory(_Base):
    class Meta:
        model = Faq

    question = factory.Sequence(lambda n: f"問題 {n}")
    answer = "對應答案"
    sort_order = factory.Sequence(lambda n: n * 10)
    is_active = True


class VendorFactory(_Base):
    class Meta:
        model = Vendor

    name = factory.Sequence(lambda n: f"夥伴 {n}")
    category = "BROKER"
    description = "合作夥伴介紹"
    logo = "https://placehold.co/200"
    sort_order = factory.Sequence(lambda n: n * 10)
    is_active = True


class AdminUserFactory(_Base):
    class Meta:
        model = AdminUser

    email = factory.Sequence(lambda n: f"admin{n}@example.com")
    name = "管理者"
    role = "admin"
    is_active = True

    @factory.post_generation
    def password(obj, create, extracted, **kwargs):
        obj.set_password(extracted or "Test1234")
        if create:
            from app import db
            db.session.commit()
