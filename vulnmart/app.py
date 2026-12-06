"""VulnMart — a deliberately vulnerable online store.

Every route in this file is the real shop. The labs break
one small piece at a time with break_it.py and put it back
with fix_it.py; the correct code is what you see here.

The shop is small on purpose: products, a search box,
reviews, orders, an admin page, and a login. Each lab
takes one of those and shows what happens when the
security check that belongs there is missing.

Two things about this file are deliberate weaknesses, and
both are labelled wherever they matter:

- Passwords are stored as unsalted SHA-256 (see
  security.py). The classic login bypass only works when
  the password check happens inside the SQL query, and
  that needs a hash the attacker can compute. A real shop
  must use a salted slow hash.
- The debug endpoint and the cart cookie exist so Lab 06
  has something real to break. They are off / safe in the
  code you see here.

Sessions live in memory on app.state. The store is
SQLite; the live app reads data/vulnmart.db and seeds it
from data/seed.json on first start. The tests and the
verify scripts build their own app with an in-memory
store instead, so they work without Docker.
"""

import base64
import json
import os
import pickle
import time
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse

from vulnmart.security import (
    check_password_strength,
    escape_html,
    hash_password,
    new_session_token,
    verify_password,
)
from vulnmart.store import Store

# Lab 06: the debug endpoint only answers when this is True.
# It is False in the correct code. The lab breaks it by
# flipping this flag — and the fix flips it back.
DEBUG = False

SESSION_TTL_SECONDS = 1800
LOCKOUT_THRESHOLD = 5
LOCKOUT_SECONDS = 300


def _error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status, content={"error": {"code": code, "message": message}}
    )


def _public_product(row) -> dict:
    return {
        "id": row["id"],
        "sku": row["sku"],
        "name": row["name"],
        "description": row["description"],
        "price_cents": row["price_cents"],
        "stock": row["stock"],
    }


def create_app(
    store: Store | None = None,
    session_ttl: int = SESSION_TTL_SECONDS,
    lockout_seconds: int = LOCKOUT_SECONDS,
) -> FastAPI:
    """Build the shop. Tests and verify scripts pass their
    own in-memory store and short timeouts so the drills
    run fast; the live app uses the defaults."""
    if store is None:
        store = Store(":memory:")
    app = FastAPI(title="VulnMart")
    app.state.store = store
    app.state.sessions = {}
    app.state.failed_logins = {}
    app.state.lockouts = {}
    app.state.session_ttl = session_ttl
    app.state.lockout_seconds = lockout_seconds

    def _record_failed_login(username: str) -> None:
        attempts = app.state.failed_logins.setdefault(username, [])
        attempts.append(time.time())
        if len(attempts) >= LOCKOUT_THRESHOLD:
            app.state.lockouts[username] = time.time() + app.state.lockout_seconds
            app.state.failed_logins[username] = []

    def _current_user(request: Request):
        token = request.cookies.get("session")
        if not token:
            return None
        session = app.state.sessions.get(token)
        if session is None:
            return None
        if session["expires_at"] < time.time():
            del app.state.sessions[token]
            return None
        return session

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/", response_class=HTMLResponse)
    def home():
        products = store.list_products()
        rows = "".join(
            f'<li><a href="/products/{p["id"]}">{escape_html(p["name"])}</a>'
            f' — ${p["price_cents"] / 100:.2f}</li>'
            for p in products
        )
        return (
            "<h1>VulnMart</h1>"
            "<p>A small online store. Everything here runs on"
            " your own laptop, for learning only.</p>"
            f"<ul>{rows}</ul>"
            '<p><a href="/search?q=lamp">Search for "lamp"</a></p>'
            "<p>Log in with the demo accounts — alice, bob, or"
            " carol (the admin) — and the demo passwords from"
            " Lab 00.</p>"
        )

    @app.get("/products")
    def list_products():
        return {"products": [_public_product(p) for p in store.list_products()]}

    @app.get("/products/{product_id}", response_class=HTMLResponse)
    def product_page(product_id: int):
        product = store.get_product(product_id)
        if product is None:
            return HTMLResponse("<h1>Not found</h1>", status_code=404)
        reviews = store.list_reviews(product_id)
        review_html = "".join(
            f'<li><strong>{escape_html(r["username"])}</strong>'
            f' — {r["rating"]}/5<br>{escape_html(r["body"])}</li>'
            for r in reviews
        )
        return (
            f"<h1>{escape_html(product['name'])}</h1>"
            f"<p>{escape_html(product['description'])}</p>"
            f"<p>Price: ${product['price_cents'] / 100:.2f}"
            f" — Stock: {product['stock']}</p>"
            "<h2>Reviews</h2>"
            f"<ul>{review_html}</ul>"
            "<h2>Write a review</h2>"
            f'<form method="post" action="/products/{product_id}/reviews">'
            'Rating (1-5): <input name="rating" value="5"><br>'
            'Review: <input name="body" size="60"><br>'
            '<input type="submit" value="Post review">'
            "</form>"
        )

    @app.get("/search")
    def search(q: str = ""):
        rows = store.query(
            "SELECT id, sku, name, description, price_cents, stock"
            " FROM products WHERE name LIKE ? OR description LIKE ?",
            ("%" + q + "%", "%" + q + "%"),
        )
        return {"query": q, "results": [_public_product(r) for r in rows]}

    @app.post("/login")
    def login(request: Request, username: str = Form(...), password: str = Form(...)):
        locked_until = app.state.lockouts.get(username, 0)
        if locked_until > time.time():
            return _error(429, "locked_out", "Too many failed logins — try again later")
        rows = store.query(
            "SELECT id, username, role FROM users"
            " WHERE username = ? AND password_hash = ?",
            (username, hash_password(password)),
        )
        if not rows:
            _record_failed_login(username)
            return _error(401, "unauthorized", "Wrong username or password")
        row = rows[0]
        token = new_session_token()
        request.app.state.sessions[token] = {
            "username": row["username"],
            "role": row["role"],
            "expires_at": time.time() + request.app.state.session_ttl,
        }
        response = JSONResponse(
            content={
                "ok": True,
                "username": row["username"],
                "role": row["role"],
            }
        )
        # HttpOnly keeps JavaScript (including an XSS payload)
        # from reading the cookie; SameSite=lax keeps other
        # sites from using it. There is deliberately no
        # Secure flag here: the lab runs on plain HTTP, and a
        # Secure cookie is never sent back over HTTP, so the
        # shop would stop working in a browser. On a real
        # deployment behind HTTPS, add secure=True — Lab 05
        # explains why.
        response.set_cookie(
            "session",
            token,
            httponly=True,
            samesite="lax",
            path="/",
        )
        return response

    @app.post("/logout")
    def logout(request: Request):
        token = request.cookies.get("session")
        if token:
            request.app.state.sessions.pop(token, None)
        response = JSONResponse(content={"ok": True})
        response.delete_cookie("session", path="/")
        return response

    @app.get("/me")
    def me(request: Request):
        user = _current_user(request)
        if user is None:
            return _error(401, "unauthorized", "Log in first")
        user_row = store.get_user(user["username"])
        return {
            "id": user_row["id"],
            "username": user_row["username"],
            "full_name": user_row["full_name"],
            "email": user_row["email"],
            "role": user_row["role"],
        }

    @app.get("/admin", response_class=HTMLResponse)
    def admin(request: Request):
        user = _current_user(request)
        if user is None:
            return _error(401, "unauthorized", "Log in first")
        if user["role"] != "admin":
            return _error(403, "forbidden", "Admins only")
        users = store.query("SELECT username, role FROM users ORDER BY id")
        lines = "".join(
            f'<li>{escape_html(u["username"])} — {escape_html(u["role"])}</li>'
            for u in users
        )
        return (
            "<h1>Admin</h1>"
            "<p>The shop's users. Only admins can see this page.</p>"
            f"<ul>{lines}</ul>"
        )

    @app.get("/orders/{order_id}")
    def get_order(request: Request, order_id: int):
        user = _current_user(request)
        if user is None:
            return _error(401, "unauthorized", "Log in first")
        order = store.get_order(order_id)
        if order is None:
            return _error(404, "not_found", "No such order")
        owner = store.query(
            "SELECT username FROM users WHERE id = ?", (order["user_id"],)
        )[0]
        if user["role"] != "admin" and owner["username"] != user["username"]:
            return _error(403, "forbidden", "That order is not yours")
        items = store.query(
            "SELECT product_id, qty, price_cents FROM order_items WHERE order_id = ?",
            (order_id,),
        )
        return {
            "id": order["id"],
            "user_id": order["user_id"],
            "total_cents": order["total_cents"],
            "status": order["status"],
            "items": [dict(i) for i in items],
        }

    @app.post("/products/{product_id}/reviews")
    def post_review(
        request: Request,
        product_id: int,
        rating: int = Form(...),
        body: str = Form(...),
    ):
        user = _current_user(request)
        if user is None:
            return _error(401, "unauthorized", "Log in first")
        if store.get_product(product_id) is None:
            return _error(404, "not_found", "No such product")
        if not 1 <= rating <= 5:
            return _error(400, "bad_rating", "Rating must be 1 to 5")
        store.add_review(product_id, user["username"], rating, body)
        return {"ok": True, "product_id": product_id}

    @app.post("/account/password")
    def change_password(
        request: Request, new_password: str = Form(...)
    ):
        user = _current_user(request)
        if user is None:
            return _error(401, "unauthorized", "Log in first")
        ok, reason = check_password_strength(new_password)
        if not ok:
            return _error(400, "weak_password", reason)
        store.set_password(user["username"], hash_password(new_password))
        return {"ok": True}

    @app.get("/debug")
    def debug():
        if not DEBUG:
            return _error(404, "not_found", "No such page")
        users = store.query("SELECT username, role, payment_token FROM users")
        return {
            "debug": True,
            "db_path": os.environ.get("VULNMART_DB", "data/vulnmart.db"),
            "session_ttl_seconds": SESSION_TTL_SECONDS,
            "users": [dict(u) for u in users],
        }

    @app.get("/cart")
    def get_cart(request: Request):
        raw = request.cookies.get("cart")
        if not raw:
            return {"cart": {"items": []}}
        try:
            cart = json.loads(raw)
        except (ValueError, TypeError):
            return _error(400, "bad_cart", "The cart cookie is not valid JSON")
        if not isinstance(cart, dict) or "items" not in cart:
            return _error(400, "bad_cart", "The cart cookie is not a cart")
        return {"cart": cart}

    return app


def _load_module_app() -> FastAPI:
    """The app uvicorn serves: a file-backed store, seeded
    from data/seed.json on first start."""
    root = Path(__file__).resolve().parent.parent
    db_path = os.environ.get("VULNMART_DB", str(root / "data" / "vulnmart.db"))
    store = Store(db_path)
    store.seed(root / "data" / "seed.json")
    return create_app(store=store)


app = _load_module_app()
