"""Shared fixtures: a seeded in-memory store and API
clients pointed at it, so the tests run with no Docker
and no network.

Alice and Carol are separate clients — they must not
share a session cookie.
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from vulnmart.app import create_app
from vulnmart.store import Store

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture()
def store():
    """A fresh in-memory store, seeded with the demo data."""
    store = Store(":memory:")
    store.seed(ROOT / "data" / "seed.json")
    return store


def _make_client(store, **kwargs):
    return TestClient(create_app(store=store, **kwargs))


@pytest.fixture()
def client(store):
    """An API client pointed at the seeded store."""
    return _make_client(store)


@pytest.fixture()
def alice(store):
    """A client logged in as Alice, the ordinary customer."""
    client = _make_client(store)
    resp = client.post("/login", data={"username": "alice", "password": "alice-demo"})
    assert resp.status_code == 200
    return client


@pytest.fixture()
def carol(store):
    """A client logged in as Carol, the admin."""
    client = _make_client(store)
    resp = client.post("/login", data={"username": "carol", "password": "carol-demo"})
    assert resp.status_code == 200
    return client
