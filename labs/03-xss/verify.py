#!/usr/bin/env python3
"""Check the shop behaves the way Lab 03 needs it to.

A normal review still renders. The script review is
stored, but the product page contains no raw script
tag — the escaped text is visible instead.

Run from the repo root:

    python labs/03-xss/verify.py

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
    assert resp.status_code == 200, f"login failed: {resp.text[:120]}"

    resp = client.post(
        "/products/1/reviews", data={"rating": 5, "body": "Great lamp!"}
    )
    check(
        "a normal review still posts",
        resp.status_code == 200 and resp.json().get("ok") is True,
        f"got {resp.status_code}",
    )

    page = client.get("/products/1").text
    check(
        "the normal review renders on the product page",
        "Great lamp!" in page,
        "review text missing from the page",
    )

    payload = '<script>alert("pwned")</script>'
    resp = client.post(
        "/products/1/reviews", data={"rating": 1, "body": payload}
    )
    check(
        "the script review is stored",
        resp.status_code == 200 and resp.json().get("ok") is True,
        f"got {resp.status_code}",
    )

    page = client.get("/products/1").text
    check(
        "the product page contains no raw script tag",
        payload not in page,
        "raw <script> found in the page",
    )
    check(
        "the escaped review text is visible instead",
        "&lt;script&gt;alert" in page,
        "escaped text missing from the page",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
