"""GET /api/vendors。"""
from __future__ import annotations

from tests.factories import VendorFactory


def test_list_returns_active_only(client, db):
    VendorFactory(name="A", is_active=True)
    VendorFactory(name="B", is_active=False)

    res = client.get("/api/vendors")
    names = [v["name"] for v in res.get_json()["data"]]
    assert names == ["A"]


def test_filter_by_category_case_insensitive(client, db):
    VendorFactory(name="券商", category="BROKER")
    VendorFactory(name="資料", category="DATA")

    res = client.get("/api/vendors?category=broker")
    data = res.get_json()["data"]
    assert len(data) == 1
    assert data[0]["category"] == "BROKER"


def test_sorted_by_sort_order(client, db):
    VendorFactory(name="後", sort_order=20)
    VendorFactory(name="前", sort_order=10)

    res = client.get("/api/vendors")
    names = [v["name"] for v in res.get_json()["data"]]
    assert names == ["前", "後"]


def test_empty(client, db):
    res = client.get("/api/vendors")
    assert res.get_json()["data"] == []
