#!/usr/bin/env python3
"""Check the shop behaves the way Lab 05 needs it to.

/me returns only public fields. The login response has
no password hash. The cookie carries HttpOnly and
SameSite. And the shop still works.

Run from the repo root:

    python labs/05-sensitive-data/verify.py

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
    client = TestClient(create_app(store=store))

    resp = client.post("/login", data={"username": "alice", "password": "alice-demo"})
    check(
        "Alice can still log in",
        resp.status_code == 200 and resp.json().get("username") == "alice",
        f"got {resp.status_code}",
    )

    check(
        "the login response has no password hash",
        "password_hash" not in resp.json(),
        f"got {resp.json()}",
    )

    cookie = resp.headers.get("set-cookie", "")
    check(
        "the session cookie is HttpOnly",
        "httponly" in cookie.lower(),
        f"got {cookie}",
    )
    check(
        "the session cookie is SameSite",
        "samesite" in cookie.lower(),
        f"got {cookie}",
    )

    resp = client.get("/me")
    body = resp.json()
    check(
        "/me returns Alice's public fields",
        resp.status_code == 200 and body.get("username") == "alice",
        f"got {resp.status_code}",
    )
    leaked = [k for k in ("password_hash", "internal_notes", "payment_token") if k in body]
    check(
        "/me leaks none of the secrets",
        not leaked,
        f"leaked: {leaked}",
    )

    resp = client.get("/products")
    check(
        "the shop still works",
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
