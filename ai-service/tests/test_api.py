import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import get_settings

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("AI_SERVICE_API_KEY", "local-test-api-key")
    get_settings.cache_clear()
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        get_settings.cache_clear()


@pytest.fixture
def auth_headers():
    settings = get_settings()

    return {
        "X-API-Key": (
            settings.ai_service_api_key.get_secret_value()
        )
    }


@pytest.fixture
def event_payload():
    return {
        "event_name": "Future Table: Warisan Pangan Nusantara",
        "description": "Perayaan warisan pangan Indonesia.",
        "event_date": "2026-12-28",
        "event_time": "18.00 WIB",
        "location": "Jakarta, Indonesia",
        "activities": [
            "Communal dining",
            "Eksplorasi rempah Nusantara",
        ],
    }

def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_caption_without_api_key(client, event_payload):
    response = client.post(
        "/generate/caption",
        json=event_payload,
    )

    assert response.status_code == 401


def test_caption_with_invalid_api_key(client, event_payload):
    response = client.post(
        "/generate/caption",
        headers={"X-API-Key": "invalid-test-key"},
        json=event_payload,
    )

    assert response.status_code == 401

def test_caption_empty_request(client, auth_headers):
    response = client.post(
        "/generate/caption",
        headers=auth_headers,
        json={},
    )

    assert response.status_code == 422


def test_caption_invalid_style(
    client,
    auth_headers,
    event_payload,
):
    payload = {
        **event_payload,
        "style": "invalid_style",
    }

    response = client.post(
        "/generate/caption",
        headers=auth_headers,
        json=payload,
    )

    assert response.status_code == 422

def test_poster_without_api_key(client, event_payload):
    response = client.post(
        "/generate/poster",
        json=event_payload,
    )

    assert response.status_code == 401


def test_poster_with_invalid_api_key(client, event_payload):
    response = client.post(
        "/generate/poster",
        headers={"X-API-Key": "invalid-test-key"},
        json=event_payload,
    )

    assert response.status_code == 401

def test_poster_empty_request(client, auth_headers):
    response = client.post(
        "/generate/poster",
        headers=auth_headers,
        json={},
    )

    assert response.status_code == 422


def test_poster_invalid_theme(
    client,
    auth_headers,
    event_payload,
):
    payload = {
        **event_payload,
        "theme": "invalid_theme",
    }

    response = client.post(
        "/generate/poster",
        headers=auth_headers,
        json=payload,
    )

    assert response.status_code == 422


def test_product_recommendations_with_null_description(client, auth_headers):
    url = "/recommend/products"
    payload = {"event_id": "900013", "name": "Es Bunga dan Serai"}
    response = client.post(
        url, headers=auth_headers, json={**payload, "description": None}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "model"
    product_ids = [item["product_id"] for item in body["items"]]
    assert 2 <= len(product_ids) <= 3
    assert product_ids[:2] == ["JV-tropical-blue", "JV-lemongrass"]
    assert all(
        item["product_id"].startswith("JV-") and item["name"] and item["category"]
        for item in body["items"]
    )

    omitted = client.post(url, headers=auth_headers, json=payload)
    assert omitted.status_code == 200
    assert omitted.json() == body


def test_product_recommendations_apply_described_rice_constraints(client, auth_headers):
    response = client.post(
        "/recommend/products",
        headers=auth_headers,
        json={
            "event_id": "AR-005",
            "name": "Tumis Beras Cokelat untuk Dapur Komunitas",
            "description": (
                "Gunakan beras cokelat satu varietas. Beras campur dikecualikan. "
                "Tambahkan minyak kelapa netral dan kecap asin kedelai untuk bumbu."
            ),
        },
    )

    assert response.status_code == 200
    assert response.json()["source"] == "model"
    assert [item["product_id"] for item in response.json()["items"]] == [
        "JV-menthik-susu-brown-rice",
        "JV-kecap-asin-kedelai",
        "JV-organic-coconut-cooking-oil",
    ]
