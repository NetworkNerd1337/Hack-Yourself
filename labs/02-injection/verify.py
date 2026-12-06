#!/usr/bin/env python3
"""Check the shop behaves the way Lab 02 needs it to.

A normal search still finds the Desk Lamp. The
injection search returns nothing. Alice still logs in
with her real password, and the bypass login is refused.

Run from the repo root:

    python labs/02-injection/verify.py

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

    resp = client.get("/search", params={"q": "lamp"})
    names = [p["name"] for p in resp.json().get("results", [])]
    check(
        "a normal search for 'lamp' still finds the Desk Lamp",
        resp.status_code == 200 and names == ["Desk Lamp"],
        f"got {names}",
    )

    resp = client.get("/search", params={"q": "' OR '1'='1"})
    results_count = len(resp.json().get("results", []))
    check(
        "the injection search returns nothing",
        resp.status_code == 200 and results_count == 0,
        f"got {results_count} products",
    )

    resp = client.post("/login", data={"username": "alice", "password": "alice-demo"})
    check(
        "Alice still logs in with her real password",
        resp.status_code == 200 and resp.json().get("username") == "alice",
        f"got {resp.status_code}",
    )

    resp = client.post(
        "/login",
        data={"username": "' OR '1'='1' --", "password": "anything"},
    )
    check(
        "the login bypass is refused",
        resp.status_code == 401,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.post(
        "/login", data={"username": "alice", "password": "wrong-password"}
    )
    check(
        "a wrong password is still refused",
        resp.status_code == 401,
        f"got {resp.status_code}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
