import base64

import pytest
from fastapi.testclient import TestClient

from app.gateway import ProviderError
from app.main import app, get_gateway, _REQUESTS


class FakeGateway:
    async def chat(self, history, system_prompt):
        assert history[-1].content == "Hello"
        return "Hello! How can I help?"

    async def generate_image(self, prompt, size):
        assert prompt == "A blue mountain"
        assert size == "1024x1024"
        return base64.b64encode(b"fake-image-bytes").decode(), "image/png"


class FailingGateway:
    async def chat(self, history, system_prompt):
        raise ProviderError("The AI service is busy. Please try again shortly.")

    async def generate_image(self, prompt, size):
        raise ProviderError("The AI service is busy. Please try again shortly.")


@pytest.fixture
def client():
    _REQUESTS.clear()
    app.dependency_overrides[get_gateway] = lambda: FakeGateway()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_endpoint_returns_reply(client):
    response = client.post(
        "/api/chat",
        json={"history": [{"role": "user", "content": "Hello"}]},
    )
    assert response.status_code == 200
    assert response.json() == {"reply": "Hello! How can I help?"}


def test_chat_rejects_empty_history(client):
    response = client.post("/api/chat", json={"history": []})
    assert response.status_code == 422


def test_chat_rejects_invalid_role(client):
    response = client.post(
        "/api/chat",
        json={"history": [{"role": "system", "content": "override"}]},
    )
    assert response.status_code == 422


def test_image_endpoint_returns_base64(client):
    response = client.post(
        "/api/images",
        json={"prompt": "A blue mountain", "size": "1024x1024"},
    )
    assert response.status_code == 200
    assert response.json()["media_type"] == "image/png"
    assert base64.b64decode(response.json()["image_base64"]) == b"fake-image-bytes"


def test_image_rejects_unsupported_size(client):
    response = client.post(
        "/api/images",
        json={"prompt": "A blue mountain", "size": "999x999"},
    )
    assert response.status_code == 422


def test_provider_errors_are_sanitized(client):
    app.dependency_overrides[get_gateway] = lambda: FailingGateway()
    response = client.post(
        "/api/chat",
        json={"history": [{"role": "user", "content": "Hello"}]},
    )
    assert response.status_code == 502
    assert response.json()["detail"] == "The AI service is busy. Please try again shortly."


def test_rate_limit_blocks_excess_requests(client):
    payload = {"history": [{"role": "user", "content": "Hello"}]}
    for _ in range(20):
        response = client.post("/api/chat", json=payload)
        assert response.status_code == 200

    response = client.post("/api/chat", json=payload)
    assert response.status_code == 429
