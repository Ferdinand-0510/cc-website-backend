"""合作夥伴 Model。"""
from __future__ import annotations

from datetime import datetime

from app import db


class Vendor(db.Model):
    """合作夥伴資料表。對應前端 Vendor 型別。"""

    __tablename__ = "vendors"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(64), nullable=False)
    description = db.Column(db.Text, nullable=False)
    logo = db.Column(db.String(512))
    website = db.Column(db.String(512))
    sort_order = db.Column(db.Integer, default=0, nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:
        return f"<Vendor {self.id} {self.name}>"
