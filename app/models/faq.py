"""常見問題 Model。"""
from __future__ import annotations

from datetime import datetime

from app import db


class Faq(db.Model):
    """FAQ 問答資料表。"""

    __tablename__ = "faqs"

    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(255), nullable=False)
    answer = db.Column(db.Text, nullable=False)
    sort_order = db.Column(db.Integer, default=0, nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:
        return f"<Faq {self.id} {self.question[:20]}...>"
