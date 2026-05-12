"""付款記錄 Model:對應綠界 ECPay 訂單。"""
from __future__ import annotations

from datetime import datetime

from app import db


class Payment(db.Model):
    """單筆付款。每筆 Registration 可能有 0..N 筆 Payment(重試會多開)。"""

    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    registration_id = db.Column(
        db.Integer,
        db.ForeignKey("registrations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    method = db.Column(db.String(16), nullable=False)  # CREDIT / ATM / ALL
    amount = db.Column(db.Integer, nullable=False)

    # 狀態:pending(已建單未付) / atm_issued(ATM 取號等入帳) / paid / failed
    status = db.Column(db.String(16), default="pending", nullable=False, index=True)

    # 綠界對應欄位
    merchant_trade_no = db.Column(
        db.String(32), unique=True, nullable=False, index=True
    )
    ecpay_trade_no = db.Column(db.String(32))
    ecpay_payment_date = db.Column(db.DateTime)

    # 最新一次 callback 的原始 form data(JSON 字串,留作 audit / debug)
    raw_callback = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    registration = db.relationship("Registration", back_populates="payments")

    def __repr__(self) -> str:
        return f"<Payment {self.id} {self.merchant_trade_no} {self.status}>"
