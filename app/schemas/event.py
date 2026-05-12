"""Event 序列化 Schema。輸出採 camelCase 對齊前端 TS 型別。"""
from __future__ import annotations

from marshmallow import Schema, fields


class EventSchema(Schema):
    """活動完整序列化(列表 / 詳情共用)。"""

    id = fields.Int()
    slug = fields.Str()
    title = fields.Str()
    excerpt = fields.Str()
    description = fields.Str()
    date = fields.Date()
    location = fields.Str()
    cover = fields.Str()
    tag = fields.Str()
    tagLabel = fields.Str(attribute="tag_label")
    capacity = fields.Int()
    price = fields.Int()
    availableSeats = fields.Int(attribute="available_seats", dump_only=True)


event_schema = EventSchema()
events_schema = EventSchema(many=True)
