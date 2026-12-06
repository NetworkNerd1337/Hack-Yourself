#!/usr/bin/env python3
"""Check the shop behaves the way Lab 04 needs it to.

A correct login works. A session dies after its short
life. Five bad logins lock the account and a sixth is
refused, while another user's login still works. "123"
is refused as a new password and a strong password is
accepted.

Run from the repo root:

    python labs/04-broken-auth/verify.py

Exit code 0 means every check passed.
"""

import argparse
import sys
import time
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

    def fresh_app(**kwargs):
        store = Store(":memory:")
        store.seed(args.root / "data" / "seed.json")
        return create_app(store=store, **kwargs)

    # The expiry drill uses short timeouts so the test runs
    # fast; the live app uses thirty minutes and five minutes.
    short_app = fresh_app(session_ttl=2, lockout_seconds=2)
    short_client = TestClient(short_app)
    resp = short_client.post(
        "/login", data={"username": "alice", "password": "alice-demo"}
    )
    assert resp.status_code == 200, f"login failed: {resp.text[:120]}"
    time.sleep(3)
    resp = short_client.get("/me")
    check(
        "a session is dead after its short life",
        resp.status_code == 401,
        f"got {resp.status_code}",
    )

    app = fresh_app()
    alice = TestClient(app)
    resp = alice.post("/login", data={"username": "alice", "password": "alice-demo"})
    check(
        "a correct login still works",
        resp.status_code == 200 and resp.json().get("username") == "alice",
        f"got {resp.status_code}",
    )

    bob = TestClient(app)
    for _ in range(5):
        resp = bob.post(
            "/login", data={"username": "bob", "password": "wrong-password"}
        )
        assert resp.status_code == 401, f"bad login returned {resp.status_code}"
    resp = bob.post("/login", data={"username": "bob", "password": "bob-demo"})
    check(
        "five bad logins lock the account — the sixth is refused",
        resp.status_code == 429,
        f"got {resp.status_code}",
    )

    resp = alice.get("/me")
    check(
        "the lockout is per user — Alice still works",
        resp.status_code == 200 and resp.json().get("username") == "alice",
        f"got {resp.status_code}",
    )

    carol = TestClient(app)
    resp = carol.post(
        "/login", data={"username": "carol", "password": "carol-demo"}
    )
    assert resp.status_code == 200, f"login failed: {resp.text[:120]}"
    resp = carol.post("/account/password", data={"new_password": "123"})
    check(
        '"123" is refused as a new password',
        resp.status_code == 400,
        f"got {resp.status_code}",
    )
    resp = carol.post(
        "/account/password", data={"new_password": "Str0ng-Password-99"}
    )
    check(
        "a strong password is accepted",
        resp.status_code == 200 and resp.json().get("ok") is True,
        f"got {resp.status_code}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
