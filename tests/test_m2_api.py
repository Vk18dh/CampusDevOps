"""Automated tests for Milestone 2: Auth, DB persistence, RBAC, waitlist promotion & stats."""

import os
import tempfile

# Use an isolated temporary SQLite database for tests so dev data is never polluted.
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"

import pytest
from fastapi.testclient import TestClient

from backend.database import Base, engine
from backend.main import app


@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


client = TestClient(app)


def _auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _register(name: str, email: str, password: str = "secret123", role: str = "student") -> dict:
    resp = client.post(
        "/auth/register",
        json={"name": name, "email": email, "password": password, "role": role},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_health_and_frontend():
    h = client.get("/health")
    assert h.status_code == 200
    assert h.json()["version"] == "0.2.0"

    page = client.get("/")
    assert page.status_code == 200
    assert "Campus Event" in page.text


def test_auth_rbac_and_waitlist_promotion_flow():
    admin = _register("Admin", "admin@campus.edu", role="admin")
    alice = _register("Alice", "alice@campus.edu")
    bob = _register("Bob", "bob@campus.edu")
    charlie = _register("Charlie", "charlie@campus.edu")

    # Student cannot create an event -> 403 Forbidden
    forbidden = client.post(
        "/events",
        json={"title": "Unauthorized Event", "capacity": 5},
        headers=_auth_header(alice["access_token"]),
    )
    assert forbidden.status_code == 403

    # Admin creates an event with capacity = 1
    ev = client.post(
        "/events",
        json={"title": "Docker 101", "location": "Lab A", "capacity": 1},
        headers=_auth_header(admin["access_token"]),
    )
    assert ev.status_code == 201
    event_id = ev.json()["id"]

    # Alice registers -> CONFIRMED
    r_alice = client.post(
        f"/events/{event_id}/register",
        headers=_auth_header(alice["access_token"]),
    )
    assert r_alice.status_code == 201
    assert r_alice.json()["status"] == "CONFIRMED"

    # Duplicate registration -> 409 Conflict
    dup = client.post(
        f"/events/{event_id}/register",
        headers=_auth_header(alice["access_token"]),
    )
    assert dup.status_code == 409

    # Bob & Charlie -> WAITLISTED #1 and #2
    r_bob = client.post(
        f"/events/{event_id}/register",
        headers=_auth_header(bob["access_token"]),
    )
    r_charlie = client.post(
        f"/events/{event_id}/register",
        headers=_auth_header(charlie["access_token"]),
    )
    assert r_bob.json()["status"] == "WAITLISTED"
    assert r_bob.json()["waitlist_position"] == 1
    assert r_charlie.json()["waitlist_position"] == 2

    # Alice cancels -> Bob is automatically promoted!
    cancel = client.delete(
        f"/events/{event_id}/register",
        headers=_auth_header(alice["access_token"]),
    )
    assert cancel.status_code == 200
    assert cancel.json()["promoted_student"]["student_email"] == "bob@campus.edu"

    # Verify Bob received a PROMOTED notification
    notifs = client.get(
        "/notifications/me",
        headers=_auth_header(bob["access_token"]),
    ).json()
    assert any(n["kind"] == "PROMOTED" for n in notifs)

    # Admin stats reflect current state
    stats = client.get("/admin/stats", headers=_auth_header(admin["access_token"]))
    assert stats.status_code == 200
    body = stats.json()
    assert body["total_users"] == 4
    assert body["total_events"] == 1
    assert body["total_confirmed"] == 1
    assert body["total_waitlisted"] == 1
