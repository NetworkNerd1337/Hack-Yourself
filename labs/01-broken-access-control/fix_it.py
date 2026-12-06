#!/usr/bin/env python3
"""Put the shop back the way Lab 01 describes: the admin
page checks the role again, and the order page checks
that the order belongs to the caller.

Run from the repo root:

    python labs/01-broken-access-control/fix_it.py
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "admin-check",
        "vulnmart/app.py",
        """        user = _current_user(request)
        if user is None:
            return _error(401, "unauthorized", "Log in first")
        if user["role"] != "admin":
            return _error(403, "forbidden", "Admins only")
""",
        """        # No authorization check at all: anyone can open the admin page.
""",
    ),
    (
        "order-owner-check",
        "vulnmart/app.py",
        """        owner = store.query(
            "SELECT username FROM users WHERE id = ?", (order["user_id"],)
        )[0]
        if user["role"] != "admin" and owner["username"] != user["username"]:
            return _error(403, "forbidden", "That order is not yours")
""",
        """        # No ownership check: any logged-in user can read any order.
""",
    ),
]


def apply(direction: str, root: Path, names: list[str] | None = None) -> None:
    apply_replacements(root, REPLACEMENTS, direction, names)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=repo_root())
    parser.add_argument("--names", nargs="*", default=None)
    args = parser.parse_args()
    apply("fix", args.root, args.names)


if __name__ == "__main__":
    main()
