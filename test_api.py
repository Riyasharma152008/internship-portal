import sys
import os

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import create_app  # noqa: E402

ADMIN = "test-admin-token"


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE_PATH": str(tmp_path / "test.db"),
        "ADMIN_TOKEN": ADMIN,
    })
    return app.test_client()


def payload(internship_id=1, **overrides):
    data = {
        "internship_id": internship_id,
        "name": "Asha Verma",
        "email": "asha@example.com",
        "phone": "98765 43210",
        "resume": "",
        "note": "I want to learn front-end development.",
    }
    data.update(overrides)
    return data


def test_lists_all_seeded_internships(client):
    r = client.get("/api/internships")
    assert r.status_code == 200
    assert len(r.get_json()) == 8


def test_search_combines_with_filter(client):
    data = client.get("/api/internships?q=design&mode=Remote").get_json()
    assert data
    assert all(i["work_mode"] == "Remote" for i in data)
    assert any(i["id"] == 2 for i in data)


def test_duration_filter(client):
    data = client.get("/api/internships?duration=long").get_json()
    assert data and all(i["duration_months"] >= 7 for i in data)


def test_detail_and_not_found(client):
    assert client.get("/api/internships/1").status_code == 200
    r = client.get("/api/internships/999")
    assert r.status_code == 404
    assert "error" in r.get_json()


def test_valid_application_is_created(client):
    r = client.post("/api/applications", json=payload(1))
    assert r.status_code == 201
    assert r.get_json()["application_number"] == 2045


def test_duplicate_application_is_blocked(client):
    client.post("/api/applications", json=payload(1))
    r = client.post("/api/applications", json=payload(1))
    assert r.status_code == 409


def test_invalid_fields_return_field_errors(client):
    r = client.post("/api/applications", json=payload(1, email="not-an-email", phone="123"))
    assert r.status_code == 400
    fields = r.get_json()["fields"]
    assert "email" in fields and "phone" in fields


def test_closed_internship_rejects_application(client):
    r = client.post("/api/applications", json=payload(5))
    assert r.status_code == 400


def test_application_for_missing_internship(client):
    r = client.post("/api/applications", json=payload(999))
    assert r.status_code == 404


def test_admin_route_requires_token(client):
    assert client.get("/api/applications").status_code == 403
    client.post("/api/applications", json=payload(1))
    r = client.get("/api/applications", headers={"X-Admin-Token": ADMIN})
    assert r.status_code == 200
    assert len(r.get_json()) == 1