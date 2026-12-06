#!/usr/bin/env python3
"""Break the shop the way Lab 03 describes: the product
page stops escaping review bodies — so a review that
says `<script>alert("pwned")</script>` is served as a
live script tag to every visitor who opens the page.

Run from the repo root:

    python labs/03-xss/break_it.py

Put it back with fix_it.py in the same folder.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import apply_replacements, repo_root

REPLACEMENTS = [
    (
        "review-escape",
        "vulnmart/app.py",
        """            f' — {r["rating"]}/5<br>{escape_html(r["body"])}</li>'
""",
        """            f' — {r["rating"]}/5<br>{r["body"]}</li>'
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
