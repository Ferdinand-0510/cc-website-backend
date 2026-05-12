"""Registration 序列化與驗證 Schema。"""
from __future__ import annotations

from marshmallow import Schema, fields, validate


class RegistrationCreateSchema(Schema):
    """POST /api/registrations 的輸入驗證。"""

    eventId = fields.Int(attribute="event_id", required=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    email = fields.Email(required=True)
    phone = fields.Str(load_default=None, validate=validate.Length(max=32))
    note = fields.Str(load_default=None)
    invoiceType = fields.Str(
        attribute="invoice_type",
        load_default="personal",
        validate=validate.OneOf(["personal", "company"]),
    )
    companyTaxId = fields.Str(
        attribute="company_tax_id",
        load_default=None,
        validate=validate.Length(max=16),
    )


class RegistrationSchema(Schema):
    """報名單序列化(回傳給前端用)。"""

    id = fields.Int()
    eventId = fields.Int(attribute="event_id")
    name = fields.Str()
    email = fields.Email()
    phone = fields.Str()
    note = fields.Str()
    invoiceType = fields.Str(attribute="invoice_type")
    companyTaxId = fields.Str(attribute="company_tax_id")
    status = fields.Str()
    createdAt = fields.DateTime(attribute="created_at")


registration_create_schema = RegistrationCreateSchema()
registration_schema = RegistrationSchema()
