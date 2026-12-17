import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import get_settings

@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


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
    url = "/api/v1/recommendations/products"
    payload = {"event_id": "900013", "name": "Es Bunga dan Serai"}
    response = client.post(
        url, headers=auth_headers, json={**payload, "description": None}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "model"
    assert [item["product_id"] for item in body["items"]] == ["P019", "P030", "P015"]
    assert all(item["name"] and item["category"] for item in body["items"])

    omitted = client.post(url, headers=auth_headers, json=payload)
    assert omitted.status_code == 200
    assert omitted.json() == body
