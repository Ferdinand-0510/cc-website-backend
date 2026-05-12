"""活動 Model。"""
from __future__ import annotations

from datetime import datetime

from app import db


class Event(db.Model):
    """活動課程資料表。對應前端 EventItem 型別。"""

    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(64), unique=True, nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    excerpt = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.Date, nullable=False, index=True)
    location = db.Column(db.String(255), nullable=False)
    cover = db.Column(db.String(512))
    tag = db.Column(db.String(32), nullable=False)
    tag_label = db.Column(db.String(64), nullable=False)
    capacity = db.Column(db.Integer, default=50, nullable=False)
    price = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # 一對多:一個活動有多筆報名
    registrations = db.relationship(
        "Registration",
        back_populates="event",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )

    @property
    def used_seats(self) -> int:
        """已佔用名額(pending + paid)。

        Note: 在 list endpoint 會造成 N+1 查詢。當活動量 > 100 筆時,
        建議改用 subquery aggregate 在 route 層一次撈出計入 schema context。
        """
        from .registration import Registration  # 避開 circular import

        return (
            Registration.query
            .filter(Registration.event_id == self.id)
            .filter(Registration.status.in_(["pending", "paid"]))
            .count()
        )

    @property
    def available_seats(self) -> int:
        return max(0, self.capacity - self.used_seats)

    def __repr__(self) -> str:
        return f"<Event {self.id} {self.slug}>"
