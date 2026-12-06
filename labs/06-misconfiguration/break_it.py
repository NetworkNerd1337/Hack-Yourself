#!/usr/bin/env python3
"""Break the shop the way Lab 06 describes: the debug
flag is flipped on, so /debug prints the shop's
configuration to anyone — and the cart handler
unpickles the cookie, so whatever a visitor sends runs
as code.

Run from the repo root:

    python labs/06-misconfiguration/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "debug-flag",
        "vulnmart/app.py",
        "DEBUG = False\n",
        "DEBUG = True\n",
    ),
    (
        "cart-pickle",
        "vulnmart/app.py",
        """        try:
            cart = json.loads(raw)
        except (ValueError, TypeError):
            return _error(400, "bad_cart", "The cart cookie is not valid JSON")
""",
        """        # The cart cookie is unpickled: whatever the visitor sends runs as code.
        cart = pickle.loads(base64.b64decode(raw))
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
