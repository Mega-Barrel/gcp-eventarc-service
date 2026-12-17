
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_healthz():
    """Health check endpoint returns 200 with body "ok"."""
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.text == "ok"

def test_valid_event_is_accepted():
    """A GCS event (bucket and name present) is accepted with 200."""
    response = client.post(
        "/",
        headers={"ce-id": "1", "ce-type": "google.cloud.storage.object.v1.finalized"},
        json={"bucket": "b", "name": "a.csv", "size": "12", "contentType": "text/csv"},
    )
    assert response.status_code == 200
    assert response.text == "ok"


def test_malformed_event_is_ignored_not_retried():
    """An event missing bucket or name is ignored with 200, so Eventarc does not retry it."""
    response = client.post("/", json={})
    assert response.status_code == 200      # 200 so Eventarc doesn't retry
    assert response.text == "ignored"
