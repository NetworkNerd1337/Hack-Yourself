"""Security helpers for VulnMart.

Two things to know before reading this file:

1. Passwords are stored as unsalted SHA-256 in this lab, on
   purpose and labelled as weak. The classic login-bypass
   payload only works when the password check happens inside
   the SQL query, and that only works when the hash is one the
   attacker can compute — unsalted SHA-256. A real shop must
   use a salted slow hash (bcrypt, argon2, or PBKDF2) and must
   never check a password inside SQL. Lab 02 fixes the
   injection; the storage weakness stays visible on purpose,
   and Lab 04's notes explain the proper storage. Do not copy
   this storage into a real app.

2. Every value here is a demo value. The seeded users,
   passwords, and payment tokens are throwaway data for a
   lab on a laptop. They protect nothing real.
"""

import hashlib
import html
import re
import secrets


def hash_password(password: str) -> str:
    """Hash a password the way this demo store does.

    Unsalted SHA-256. Weak on purpose — see the module
    docstring. The labs need a hash the SQL query itself
    can compute, so the injection in Lab 02 is real.
    """
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    return secrets.compare_digest(hash_password(password), password_hash)


def new_session_token() -> str:
    return secrets.token_hex(32)


def escape_html(text: str) -> str:
    """Escape text for safe inclusion in an HTML page."""
    return html.escape(text, quote=True)


def check_password_strength(password: str) -> tuple[bool, str]:
    """The password policy Lab 04 enforces.

    Twelve characters or more, with an upper-case letter,
    a lower-case letter, and a digit. Returns (ok, reason).
    """
    if len(password) < 12:
        return False, "a password must be at least 12 characters"
    if not re.search(r"[A-Z]", password):
        return False, "a password must contain an upper-case letter"
    if not re.search(r"[a-z]", password):
        return False, "a password must contain a lower-case letter"
    if not re.search(r"[0-9]", password):
        return False, "a password must contain a digit"
    return True, ""
