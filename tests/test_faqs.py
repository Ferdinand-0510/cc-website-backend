"""GET /api/faqs。"""
from __future__ import annotations

from tests.factories import FaqFactory


def test_list_returns_sorted_by_sort_order(client, db):
    FaqFactory(question="第三", sort_order=30)
    FaqFactory(question="第一", sort_order=10)
    FaqFactory(question="第二", sort_order=20)

    res = client.get("/api/faqs")
    assert res.status_code == 200
    questions = [item["question"] for item in res.get_json()["data"]]
    assert questions == ["第一", "第二", "第三"]


def test_inactive_faqs_excluded(client, db):
    FaqFactory(question="顯示", is_active=True)
    FaqFactory(question="隱藏", is_active=False)

    res = client.get("/api/faqs")
    questions = [item["question"] for item in res.get_json()["data"]]
    assert "顯示" in questions
    assert "隱藏" not in questions


def test_empty_returns_empty_list(client, db):
    res = client.get("/api/faqs")
    assert res.status_code == 200
    assert res.get_json()["data"] == []


def test_camel_case_keys(client, sample_faqs):
    res = client.get("/api/faqs")
    item = res.get_json()["data"][0]
    assert "sortOrder" in item
    assert "sort_order" not in item
