#!/usr/bin/env python3
"""Check the shop behaves the way Lab 06 needs it to.

/debug is 404. A JSON cart works. A pickle cart is
refused, and the marker file the payload would create
never appears. And the shop still works.

Run from the repo root:

    python labs/06-misconfiguration/verify.py

Exit code 0 means every check passed.
"""

import argparse
import base64
import json
import pickle
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


class _Marker:
    """A pickle payload that creates a marker file when
    unpickled, and returns a cart dict. Harmless by
    design: the only side effect is the marker file."""

    def __init__(self, marker: str):
        self.marker = marker

    def __reduce__(self):
        expr = (
            f"(__import__('pathlib').Path(r'{self.marker}').touch(),"
            " {'items': []})[1]"
        )
        return (eval, (expr,))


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

    resp = client.get("/debug")
    check(
        "/debug is 404",
        resp.status_code == 404,
        f"got {resp.status_code}",
    )

    cart = {"items": [{"product_id": 1, "qty": 2}]}
    client.cookies.set("cart", json.dumps(cart))
    resp = client.get("/cart")
    check(
        "a JSON cart still works",
        resp.status_code == 200 and resp.json().get("cart") == cart,
        f"got {resp.status_code} {resp.text[:120]}",
    )

    tmp = Path(tempfile.mkdtemp())
    marker = tmp / "pwned"
    payload = base64.b64encode(pickle.dumps(_Marker(str(marker)))).decode()
    client.cookies.set("cart", payload)
    resp = client.get("/cart")
    check(
        "a pickle cart is refused",
        resp.status_code == 400,
        f"got {resp.status_code} {resp.text[:120]}",
    )
    check(
        "the pickle payload never ran — no marker file",
        not marker.exists(),
        "marker file exists: the payload executed",
    )

    resp = client.get("/health")
    check(
        "the shop still works",
        resp.status_code == 200 and resp.json().get("status") == "ok",
        f"got {resp.status_code}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
