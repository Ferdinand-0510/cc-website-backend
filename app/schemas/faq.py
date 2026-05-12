"""Faq 序列化 Schema。"""
from __future__ import annotations

from marshmallow import Schema, fields


class FaqSchema(Schema):
    id = fields.Int()
    question = fields.Str()
    answer = fields.Str()
    sortOrder = fields.Int(attribute="sort_order")


faq_schema = FaqSchema()
faqs_schema = FaqSchema(many=True)
