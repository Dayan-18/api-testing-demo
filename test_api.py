"""
API test suite for JSONPlaceholder (https://jsonplaceholder.typicode.com)
using pytest + requests.

Run: pytest test_api.py -v
"""
import os

import pytest
import requests

BASE_URL = os.environ.get("API_BASE_URL", "https://jsonplaceholder.typicode.com")
TIMEOUT = 10


@pytest.fixture(scope="session")
def session():
    """Reuse one HTTP session for all tests (faster: keep-alive)."""
    with requests.Session() as s:
        s.headers.update({"Accept": "application/json"})
        yield s


# ---------- GET: status, schema, and data validation ----------

def test_get_all_posts_returns_200_and_100_items(session):
    resp = session.get(f"{BASE_URL}/posts", timeout=TIMEOUT)
    assert resp.status_code == 200
    posts = resp.json()
    assert isinstance(posts, list)
    assert len(posts) == 100


def test_get_single_post_has_expected_schema(session):
    resp = session.get(f"{BASE_URL}/posts/1", timeout=TIMEOUT)
    assert resp.status_code == 200
    post = resp.json()
    # schema validation: keys and types
    assert set(post.keys()) == {"userId", "id", "title", "body"}
    assert isinstance(post["userId"], int)
    assert isinstance(post["id"], int)
    assert isinstance(post["title"], str)
    assert post["id"] == 1


def test_get_nonexistent_post_returns_404(session):
    resp = session.get(f"{BASE_URL}/posts/9999", timeout=TIMEOUT)
    assert resp.status_code == 404


def test_response_time_under_2_seconds(session):
    resp = session.get(f"{BASE_URL}/posts", timeout=TIMEOUT)
    assert resp.elapsed.total_seconds() < 2.0


def test_content_type_is_json(session):
    resp = session.get(f"{BASE_URL}/posts/1", timeout=TIMEOUT)
    assert "application/json" in resp.headers["Content-Type"]


# ---------- Query parameters ----------

def test_filter_posts_by_user(session):
    resp = session.get(f"{BASE_URL}/posts", params={"userId": 1}, timeout=TIMEOUT)
    assert resp.status_code == 200
    posts = resp.json()
    assert len(posts) == 10
    assert all(p["userId"] == 1 for p in posts)


# ---------- POST / PUT / DELETE ----------

def test_create_post_returns_201_and_echoes_body(session):
    payload = {"title": "SAST and API testing", "body": "hello", "userId": 7}
    resp = session.post(f"{BASE_URL}/posts", json=payload, timeout=TIMEOUT)
    assert resp.status_code == 201
    created = resp.json()
    assert created["title"] == payload["title"]
    assert created["userId"] == 7
    assert "id" in created


def test_update_post_returns_200(session):
    payload = {"id": 1, "title": "updated title", "body": "new body", "userId": 1}
    resp = session.put(f"{BASE_URL}/posts/1", json=payload, timeout=TIMEOUT)
    assert resp.status_code == 200
    assert resp.json()["title"] == "updated title"


def test_delete_post_returns_200(session):
    resp = session.delete(f"{BASE_URL}/posts/1", timeout=TIMEOUT)
    assert resp.status_code == 200


# ---------- Parametrized tests: one test, many cases ----------

@pytest.mark.parametrize("resource,expected_count", [
    ("posts", 100),
    ("comments", 500),
    ("albums", 100),
    ("todos", 200),
    ("users", 10),
])
def test_collection_sizes(session, resource, expected_count):
    resp = session.get(f"{BASE_URL}/{resource}", timeout=TIMEOUT)
    assert resp.status_code == 200
    assert len(resp.json()) == expected_count
