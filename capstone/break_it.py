#!/usr/bin/env python3
"""Break the shop the way the capstone describes: five
bugs, one from each of the first five labs, planted in
different corners of the code — the admin page stops
checking the role, the search builds SQL by gluing
strings, the product page stops escaping reviews, the
login stops locking out brute force, and /me returns
the whole user row.

Run from the repo root:

    python capstone/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "labs"))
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
        "review-escape",
        "vulnmart/app.py",
        """            f' — {r["rating"]}/5<br>{escape_html(r["body"])}</li>'
""",
        """            f' — {r["rating"]}/5<br>{r["body"]}</li>'
""",
    ),
    (
        "lockout-check",
        "vulnmart/app.py",
        """        locked_until = app.state.lockouts.get(username, 0)
        if locked_until > time.time():
            return _error(429, "locked_out", "Too many failed logins — try again later")
""",
        """        # No lockout: failed logins are never counted, so brute force is free.
""",
    ),
    (
        "me-filter",
        "vulnmart/app.py",
        """        return {
            "id": user_row["id"],
            "username": user_row["username"],
            "full_name": user_row["full_name"],
            "email": user_row["email"],
            "role": user_row["role"],
        }
""",
        """        return dict(user_row)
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
