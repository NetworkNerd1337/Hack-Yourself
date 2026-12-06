#!/usr/bin/env python3
"""Check the shop is set up the way Lab 00 needs it.

The health endpoint answers, the product list has eight
products, the search works, a login works, and the
Compose file publishes nothing but 127.0.0.1 ports.

Run from the repo root:

    python labs/00-setup/verify.py

Exit code 0 means every check passed.
"""

import argparse
import json
import sys
from pathlib import Path

import yaml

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

    resp = client.get("/health")
    check(
        "the health endpoint answers",
        resp.status_code == 200 and resp.json().get("status") == "ok",
        f"got {resp.status_code}",
    )

    resp = client.get("/products")
    products = resp.json().get("products", [])
    check(
        "the product list has eight products",
        resp.status_code == 200 and len(products) == 8,
        f"got {len(products)}",
    )

    resp = client.get("/search", params={"q": "lamp"})
    names = [p["name"] for p in resp.json().get("results", [])]
    check(
        "a search for 'lamp' finds the Desk Lamp",
        resp.status_code == 200 and names == ["Desk Lamp"],
        f"got {names}",
    )

    resp = client.post("/login", data={"username": "alice", "password": "alice-demo"})
    check(
        "Alice can log in with the demo password",
        resp.status_code == 200 and resp.json().get("username") == "alice",
        f"got {resp.status_code} {resp.text[:120]}",
    )

    resp = client.get("/me")
    check(
        "a logged-in Alice can read her own record",
        resp.status_code == 200 and resp.json().get("username") == "alice",
        f"got {resp.status_code}",
    )

    seed = json.loads((args.root / "data" / "seed.json").read_text(encoding="utf-8"))
    check(
        "the seed data has three demo users and eight products",
        len(seed["users"]) == 3 and len(seed["products"]) == 8,
        f"got {len(seed['users'])} users, {len(seed['products'])} products",
    )

    compose = yaml.safe_load(
        (args.root / "docker-compose.yml").read_text(encoding="utf-8")
    )
    ports = []
    for service in compose["services"].values():
        ports.extend(service.get("ports", []))
    check(
        "the Compose stack publishes only 127.0.0.1 ports",
        bool(ports) and all(str(p).startswith("127.0.0.1:") for p in ports),
        f"got {ports}",
    )

    if all(results):
        print("All checks passed.")
        return 0
    print(f"{results.count(False)} check(s) failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
