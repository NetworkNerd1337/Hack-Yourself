#!/usr/bin/env python3
"""Break the shop the way Lab 02 describes: the search
and the login build their SQL by gluing the input into
the query string — so a search for `' OR '1'='1`
returns every product, and a login as
`' OR '1'='1' --` logs you in without a password.

Run from the repo root:

    python labs/02-injection/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "search-sql",
        "vulnmart/app.py",
        """        rows = store.query(
            "SELECT id, sku, name, description, price_cents, stock"
            " FROM products WHERE name LIKE ? OR description LIKE ?",
            ("%" + q + "%", "%" + q + "%"),
        )
""",
        """        rows = store.query(
            "SELECT id, sku, name, description, price_cents, stock"
            f" FROM products WHERE name LIKE '%{q}%' OR description LIKE '%{q}%'"
        )
""",
    ),
    (
        "login-sql",
        "vulnmart/app.py",
        """        rows = store.query(
            "SELECT id, username, role FROM users"
            " WHERE username = ? AND password_hash = ?",
            (username, hash_password(password)),
        )
""",
        """        rows = store.query(
            "SELECT id, username, role FROM users"
            f" WHERE username = '{username}'"
            f" AND password_hash = '{hash_password(password)}'"
        )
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
    apply("break", args.root, args.names)


if __name__ == "__main__":
    main()
