"""POST /api/registrations 各種情境。"""
from __future__ import annotations

from app import db as _db
from app.models import Registration
from tests.factories import EventFactory


def _valid_payload(event_id, **overrides):
    base = {
        "eventId": event_id,
        "name": "王小明",
        "email": "ming@example.com",
        "phone": "0912345678",
        "invoiceType": "personal",
    }
    base.update(overrides)
    return base


class TestCreateRegistration:
    def test_success_creates_pending_record(self, client, sample_event):
        res = client.post("/api/registrations", json=_valid_payload(sample_event.id))
        assert res.status_code == 201
        body = res.get_json()
        assert body["success"] is True
        assert body["data"]["status"] == "pending"
        assert body["data"]["eventId"] == sample_event.id
        assert Registration.query.count() == 1

    def test_invalid_json_body(self, client, sample_event):
        res = client.post(
            "/api/registrations",
            data="not-json",
            content_type="application/json",
        )
        assert res.status_code == 400
        assert res.get_json()["error"]["code"] == "INVALID_JSON"

    def test_missing_required_field(self, client, sample_event):
        payload = _valid_payload(sample_event.id)
        del payload["email"]
        res = client.post("/api/registrations", json=payload)
        assert res.status_code == 422
        assert res.get_json()["error"]["code"] == "VALIDATION_ERROR"

    def test_invalid_email_format(self, client, sample_event):
        res = client.post(
            "/api/registrations",
            json=_valid_payload(sample_event.id, email="not-an-email"),
        )
        assert res.status_code == 422
        assert res.get_json()["error"]["code"] == "VALIDATION_ERROR"

    def test_event_not_found(self, client, db):
        res = client.post("/api/registrations", json=_valid_payload(9999))
        assert res.status_code == 404
        assert res.get_json()["error"]["code"] == "EVENT_NOT_FOUND"

    def test_company_without_tax_id_rejected(self, client, sample_event):
        res = client.post(
            "/api/registrations",
            json=_valid_payload(
                sample_event.id, invoiceType="company", companyTaxId=""
            ),
        )
        assert res.status_code == 422

    def test_company_with_tax_id_succeeds(self, client, sample_event):
        res = client.post(
            "/api/registrations",
            json=_valid_payload(
                sample_event.id,
                invoiceType="company",
                companyTaxId="12345678",
            ),
        )
        assert res.status_code == 201
        reg = Registration.query.first()
        assert reg.company_tax_id == "12345678"

    def test_event_full_returns_409(self, client, db):
        evt = EventFactory(capacity=2)
        # 預先佔滿名額(2 筆 pending)
        for i in range(2):
            _db.session.add(
                Registration(
                    event_id=evt.id,
                    name=f"x{i}",
                    email=f"x{i}@example.com",
                    status="pending",
                )
            )
        _db.session.commit()

        res = client.post("/api/registrations", json=_valid_payload(evt.id))
        assert res.status_code == 409
        assert res.get_json()["error"]["code"] == "EVENT_FULL"

    def test_canceled_does_not_count_toward_capacity(self, client, db):
        evt = EventFactory(capacity=1)
        _db.session.add(
            Registration(
                event_id=evt.id,
                name="cancelled",
                email="x@example.com",
                status="canceled",
            )
        )
        _db.session.commit()

        res = client.post("/api/registrations", json=_valid_payload(evt.id))
        assert res.status_code == 201
