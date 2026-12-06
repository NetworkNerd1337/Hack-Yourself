#!/usr/bin/env python3
"""Check the shop behaves the way Lab 01 needs it to.

A visitor gets 401 on the admin page. Alice gets 403
and Carol gets 200. Alice gets 403 on Bob's order and
200 on her own, and Carol can read any order.

Run from the repo root:

    python labs/01-broken-access-control/verify.py

Exit code 0 means every check passed.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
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

    visitor = TestClient(app)
    resp = visitor.get("/admin")
    check(
        "a visitor who never logged in gets 401 on the admin page",
        resp.status_code == 401,
        f"got {resp.status_code}",
    )

    alice = logged_in("alice", "alice-demo")
    resp = alice.get("/admin")
    check(
        "Alice (a customer) gets 403 on the admin page",
        resp.status_code == 403,
        f"got {resp.status_code}",
    )

    carol = logged_in("carol", "carol-demo")
    resp = carol.get("/admin")
    check(
        "Carol (the admin) gets 200 on the admin page",
        resp.status_code == 200 and "Admin" in resp.text,
        f"got {resp.status_code}",
    )

    resp = alice.get("/orders/3")
    check(
        "Alice gets 403 on Bob's order",
        resp.status_code == 403,
        f"got {resp.status_code}",
    )

    resp = alice.get("/orders/1")
    check(
        "Alice gets 200 on her own order",
        resp.status_code == 200 and resp.json().get("id") == 1,
        f"got {resp.status_code}",
    )

    resp = carol.get("/orders/3")
    check(
        "Carol (the admin) can read any order",
        resp.status_code == 200 and resp.json().get("id") == 3,
        f"got {resp.status_code}",
    )

    resp = alice.get("/orders/99")
    check(
        "a missing order is still 404",
        resp.status_code == 404,
        f"got {resp.status_code}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
