"""活動報名 Model。"""
from __future__ import annotations

from datetime import datetime

from app import db


class Registration(db.Model):
    """報名單。每筆對應一位學員報名一場 Event。"""

    __tablename__ = "registrations"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(
        db.Integer,
        db.ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # 學員資料
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), nullable=False, index=True)
    phone = db.Column(db.String(32))
    note = db.Column(db.Text)

    # 發票資訊
    invoice_type = db.Column(db.String(16), default="personal", nullable=False)
    company_tax_id = db.Column(db.String(16))

    # 狀態:pending(待付款) / paid(已付款) / canceled(已取消)
    status = db.Column(db.String(16), default="pending", nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    event = db.relationship("Event", back_populates="registrations")

    # 同一筆報名可能有多次付款嘗試(重試 / 不同方式)
    payments = db.relationship(
        "Payment",
        back_populates="registration",
        cascade="all, delete-orphan",
        order_by="Payment.created_at.desc()",
    )

    def __repr__(self) -> str:
        return f"<Registration {self.id} {self.email} -> event {self.event_id}>"
