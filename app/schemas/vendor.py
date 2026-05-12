"""Vendor 序列化 Schema。"""
from __future__ import annotations

from marshmallow import Schema, fields


class VendorSchema(Schema):
    id = fields.Int()
    name = fields.Str()
    category = fields.Str()
    description = fields.Str()
    logo = fields.Str()
    website = fields.Str()
    sortOrder = fields.Int(attribute="sort_order")


vendor_schema = VendorSchema()
vendors_schema = VendorSchema(many=True)
