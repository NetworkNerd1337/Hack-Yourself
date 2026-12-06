#!/usr/bin/env python3
"""Check the shop behaves the way the capstone needs it
to.

Nine checks: the admin page refuses Alice, the
injection search returns nothing, the bypass login is
refused, the script review is escaped, the brute force
locks out, your record leaks nothing — and the shop
still searches, logs in, and serves orders.

Run from the repo root:

    python capstone/verify.py

Exit code 0 means every check passed.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    sys.path.insert(0, str(args.root))

    from fastapi.testclient import TestClient

    from vulnmart.app import create_app
    from vulnmart.store import Store

    results: list[bool] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append(ok)
        line = f"[{'PASS' if ok else 'FAIL'}] {name}"
        if detail and not ok:
            line += f" — {detail}"
        print(line)

    store = Store(":memory:")
    store.seed(args.root / "data" / "seed.json")
    app = create_app(store=store)

    def logged_in(username: str, password: str) -> TestClient:
        client = TestClient(app)
        resp = client.post(
            "/login", data={"username": username, "password": password}
        )
        assert resp.status_code == 200, f"login failed for {username}: {resp.text[:120]}"
        return client

    alice = logged_in("alice", "alice-demo")
    resp = alice.get("/admin")
    check(
        "the admin page refuses Alice",
        resp.status_code == 403,
        f"got {resp.status_code}",
    )

    resp = alice.get("/search", params={"q": "' OR '1'='1"})
    check(
        "the injection search returns nothing",
        resp.status_code == 200 and len(resp.json().get("results", [])) == 0,
        f"got {len(resp.json().get('results', []))} products",
    )

    resp = alice.post(
        "/login",
        data={"username": "' OR '1'='1' --", "password": "anything"},
    )
    check(
        "the login bypass is refused",
        resp.status_code == 401,
        f"got {resp.status_code}",
    )

    payload = '<script>alert("pwned")</script>'
    resp = alice.post(
        "/products/1/reviews", data={"rating": 1, "body": payload}
    )
    page = alice.get("/products/1").text
    check(
        "the script review is escaped on the product page",
        resp.status_code == 200 and payload not in page,
        "raw <script> found in the page",
    )

    bob = TestClient(app)
    for _ in range(5):
        bob.post("/login", data={"username": "bob", "password": "wrong-password"})
    resp = bob.post("/login", data={"username": "bob", "password": "bob-demo"})
    check(
        "five bad logins lock the account",
        resp.status_code == 429,
        f"got {resp.status_code}",
    )

    resp = alice.get("/me")
    body = resp.json()
    leaked = [k for k in ("password_hash", "internal_notes", "payment_token") if k in body]
    check(
        "your record leaks nothing",
        resp.status_code == 200 and not leaked,
        f"leaked: {leaked}",
    )

    resp = alice.get("/search", params={"q": "lamp"})
    check(
        "a normal search still works",
        resp.status_code == 200
        and [p["name"] for p in resp.json().get("results", [])] == ["Desk Lamp"],
        f"got {resp.text[:120]}",
    )

    resp = alice.get("/orders/1")
    check(
        "your own order still loads",
        resp.status_code == 200 and resp.json().get("id") == 1,
        f"got {resp.status_code}",
    )

    resp = alice.get("/products")
    check(
        "the shop still lists its products",
        resp.status_code == 200 and len(resp.json().get("products", [])) == 8,
        f"got {resp.status_code}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
