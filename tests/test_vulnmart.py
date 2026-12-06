"""Baseline tests for the shop: the store, the security
helpers, and the API endpoints in their correct state.
"""

import base64
import json
import pickle

from fastapi.testclient import TestClient

from vulnmart.app import create_app
from vulnmart.security import (
    check_password_strength,
    escape_html,
    hash_password,
    verify_password,
)
from vulnmart.store import Store


def test_password_hashing_round_trips():
    hashed = hash_password("alice-demo")
    assert verify_password("alice-demo", hashed)
    assert not verify_password("wrong-password", hashed)


def test_password_strength_policy():
    assert check_password_strength("Str0ng-Password-99")[0]
    assert not check_password_strength("123")[0]
    assert not check_password_strength("alllowercase12")[0]
    assert not check_password_strength("ALLUPPERCASE12")[0]
    assert not check_password_strength("NoDigitsHere!")[0]


def test_html_escaping():
    assert escape_html('<script>alert("x")</script>') == (
        "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;"
    )
    assert escape_html("plain text") == "plain text"


def test_store_seeds_and_lists(store):
    assert len(store.list_products()) == 8
    assert store.get_product(1)["name"] == "Desk Lamp"
    assert store.get_user("alice")["role"] == "customer"
    assert store.get_user("carol")["role"] == "admin"
    assert store.get_order(1)["user_id"] == 1
    assert len(store.list_reviews(1)) == 1


def test_store_search_is_parameterized(store):
    rows = store.query(
        "SELECT id FROM products WHERE name LIKE ? OR description LIKE ?",
        ("%lamp%", "%lamp%"),
    )
    assert [r["id"] for r in rows] == [1]


def test_health_and_products(client):
    assert client.get("/health").json() == {"status": "ok"}
    products = client.get("/products").json()["products"]
    assert len(products) == 8
    assert products[0]["sku"] == "VM-1001"


def test_home_page_lists_products(client):
    page = client.get("/").text
    assert "VulnMart" in page
    assert "Desk Lamp" in page


def test_login_sets_a_session_cookie(client):
    resp = client.post("/login", data={"username": "alice", "password": "alice-demo"})
    assert resp.status_code == 200
    assert "session" in resp.cookies
    cookie = resp.headers["set-cookie"]
    assert "httponly" in cookie.lower()
    assert "samesite" in cookie.lower()


def test_login_rejects_a_wrong_password(client):
    resp = client.post("/login", data={"username": "alice", "password": "nope"})
    assert resp.status_code == 401


def test_me_returns_only_public_fields(alice):
    body = alice.get("/me").json()
    assert body["username"] == "alice"
    assert body["full_name"] == "Alice Adeyemi"
    for secret in ("password_hash", "internal_notes", "payment_token"):
        assert secret not in body


def test_admin_page_needs_the_admin_role(alice, carol):
    assert alice.get("/admin").status_code == 403
    assert carol.get("/admin").status_code == 200


def test_orders_belong_to_their_owner(alice, carol):
    assert alice.get("/orders/1").status_code == 200
    assert alice.get("/orders/3").status_code == 403
    assert carol.get("/orders/3").status_code == 200


def test_search_finds_by_name_and_description(client):
    names = [p["name"] for p in client.get("/search", params={"q": "keyboard"}).json()["results"]]
    assert names == ["Mechanical Keyboard"]
    assert client.get("/search", params={"q": "' OR '1'='1"}).json()["results"] == []


def test_reviews_are_stored_and_escaped(alice):
    alice.post("/products/2/reviews", data={"rating": 5, "body": "Clicky and good."})
    page = alice.get("/products/2").text
    assert "Clicky and good." in page
    alice.post(
        "/products/2/reviews",
        data={"rating": 1, "body": '<script>alert("xss")</script>'},
    )
    page = alice.get("/products/2").text
    assert '<script>alert("xss")</script>' not in page
    assert "&lt;script&gt;" in page


def test_reviews_need_a_login(client):
    resp = client.post("/products/1/reviews", data={"rating": 5, "body": "Hi"})
    assert resp.status_code == 401


def test_password_change_enforces_the_policy(alice):
    resp = alice.post("/account/password", data={"new_password": "123"})
    assert resp.status_code == 400
    resp = alice.post("/account/password", data={"new_password": "Str0ng-Password-99"})
    assert resp.status_code == 200


def test_debug_is_off_by_default(client):
    assert client.get("/debug").status_code == 404


def test_cart_accepts_json_and_rejects_pickles(client):
    cart = {"items": [{"product_id": 1, "qty": 1}]}
    client.cookies.set("cart", json.dumps(cart))
    resp = client.get("/cart")
    assert resp.status_code == 200
    assert resp.json()["cart"] == cart

    payload = base64.b64encode(pickle.dumps({"items": []})).decode()
    client.cookies.set("cart", payload)
    resp = client.get("/cart")
    assert resp.status_code == 400


def test_logout_clears_the_session(alice):
    assert alice.get("/me").status_code == 200
    alice.post("/logout")
    assert alice.get("/me").status_code == 401


def test_lockout_after_five_bad_logins(client):
    for _ in range(5):
        assert (
            client.post("/login", data={"username": "bob", "password": "wrong"}).status_code
            == 401
        )
    resp = client.post("/login", data={"username": "bob", "password": "bob-demo"})
    assert resp.status_code == 429


def test_sessions_expire(store):
    short = TestClient(create_app(store=store, session_ttl=0))
    resp = short.post("/login", data={"username": "alice", "password": "alice-demo"})
    assert resp.status_code == 200
    assert short.get("/me").status_code == 401
