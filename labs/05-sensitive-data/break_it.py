#!/usr/bin/env python3
"""Break the shop the way Lab 05 describes: /me returns
the whole user row, the login response includes the
password hash, and the session cookie is set with no
flags — so the shop hands out secrets nobody asked for,
and any script on the page can read the session.

Run from the repo root:

    python labs/05-sensitive-data/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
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
    (
        "login-leak",
        "vulnmart/app.py",
        """        response = JSONResponse(
            content={
                "ok": True,
                "username": row["username"],
                "role": row["role"],
            }
        )
""",
        """        user_row = store.get_user(row["username"])
        response = JSONResponse(
            content={
                "ok": True,
                "username": row["username"],
                "role": row["role"],
                "password_hash": user_row["password_hash"],
            }
        )
""",
    ),
    (
        "cookie-flags",
        "vulnmart/app.py",
        """        response.set_cookie(
            "session",
            token,
            httponly=True,
            samesite="lax",
            path="/",
        )
""",
        """        response.set_cookie("session", token, path="/")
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
