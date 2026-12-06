#!/usr/bin/env python3
"""Put the shop back the way Lab 04 describes: the
login checks the lockout again, sessions expire again,
and the password change enforces the strength policy.

Run from the repo root:

    python labs/04-broken-auth/fix_it.py
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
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
        "session-expiry",
        "vulnmart/app.py",
        """        if session["expires_at"] < time.time():
            del app.state.sessions[token]
            return None
""",
        """        # Expiry is never checked: a session token works forever.
""",
    ),
    (
        "password-strength",
        "vulnmart/app.py",
        """        ok, reason = check_password_strength(new_password)
        if not ok:
            return _error(400, "weak_password", reason)
""",
        """        # No strength check: any new password is accepted, even "123".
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
