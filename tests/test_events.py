"""GET /api/events 與 by-id / by-slug。"""
from __future__ import annotations

from tests.factories import EventFactory


class TestListEvents:
    def test_empty_db_returns_empty_list(self, client, db):
        res = client.get("/api/events")
        assert res.status_code == 200
        body = res.get_json()
        assert body["success"] is True
        assert body["data"] == []

    def test_returns_active_only(self, client, db):
        EventFactory(slug="a", is_active=True)
        EventFactory(slug="b", is_active=False)
        res = client.get("/api/events")
        data = res.get_json()["data"]
        assert len(data) == 1
        assert data[0]["slug"] == "a"

    def test_camel_case_serialization(self, client, sample_event):
        res = client.get("/api/events")
        data = res.get_json()["data"][0]
        assert "tagLabel" in data
        assert "availableSeats" in data
        assert "tag_label" not in data  # snake case 不該外漏

    def test_filter_by_tag(self, client, sample_events):
        res = client.get("/api/events?tag=seminar")
        data = res.get_json()["data"]
        assert len(data) == 1
        assert data[0]["tag"] == "seminar"

    def test_invalid_limit_returns_400(self, client, db):
        res = client.get("/api/events?limit=not-int")
        assert res.status_code == 400
        assert res.get_json()["error"]["code"] == "INVALID_PARAM"


class TestGetEvent:
    def test_by_id_returns_full_detail(self, client, sample_event):
        res = client.get(f"/api/events/{sample_event.id}")
        assert res.status_code == 200
        data = res.get_json()["data"]
        assert data["id"] == sample_event.id
        assert data["description"] == sample_event.description

    def test_by_id_not_found(self, client, db):
        res = client.get("/api/events/99999")
        assert res.status_code == 404
        assert res.get_json()["error"]["code"] == "EVENT_NOT_FOUND"

    def test_by_slug_success(self, client, sample_event):
        res = client.get(f"/api/events/by-slug/{sample_event.slug}")
        assert res.status_code == 200
        assert res.get_json()["data"]["slug"] == sample_event.slug

    def test_by_slug_not_found(self, client, db):
        res = client.get("/api/events/by-slug/nope-not-here")
        assert res.status_code == 404
        assert res.get_json()["error"]["code"] == "EVENT_NOT_FOUND"

    def test_inactive_event_treated_as_not_found(self, client, db):
        evt = EventFactory(slug="hidden", is_active=False)
        res = client.get(f"/api/events/by-slug/{evt.slug}")
        assert res.status_code == 404


class TestAvailableSeats:
    def test_no_registrations_full_capacity(self, client, db):
        evt = EventFactory(capacity=50)
        res = client.get(f"/api/events/{evt.id}")
        assert res.get_json()["data"]["availableSeats"] == 50

    def test_pending_and_paid_count_used(self, client, db):
        from app import db as _db
        from app.models import Registration

        evt = EventFactory(capacity=10)
        for status in ("pending", "pending", "paid", "canceled"):
            _db.session.add(
                Registration(
                    event_id=evt.id,
                    name="x",
                    email=f"x{status}@example.com",
                    status=status,
                )
            )
        _db.session.commit()

        res = client.get(f"/api/events/{evt.id}")
        # canceled 不計、pending+paid 共 3
        assert res.get_json()["data"]["availableSeats"] == 7
