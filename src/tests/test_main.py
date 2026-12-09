
import pytest
from app.main import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_healthz(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.data == b"ok"


def test_valid_gcs_event(client, caplog):
    headers = {
        "ce-id": "evt-123",
        "ce-type": "google.cloud.storage.object.v1.finalized",
        "ce-time": "2026-12-05T10:00:00Z",
    }
    payload = {
        "bucket": "analytics-engineering-101-landing",
        "name": "orders/2026-12-05.csv",
        "size": "2048",
        "contentType": "text/csv",
        "generation": "1733392800000000",
        "storageClass": "STANDARD",
        "timeCreated": "2026-12-05T10:00:00Z",
        "updated": "2026-12-05T10:00:00Z",
        "md5Hash": "abc123==",
        "crc32c": "xyz789==",
    }

    response = client.post("/", json=payload, headers=headers)
    assert response.status_code == 200
    assert response.data == b"ok"


def test_malformed_event_returns_200(client):
    response = client.post("/", json={"unexpected": "data"})
    assert response.status_code == 200
    assert response.data == b"ignored"
