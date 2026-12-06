# Lab 06 — Misconfiguration and known vulns

The debug endpoint left on, and a component that runs
whatever it is handed.

## The concept

Two things are wrong with the shop, and neither one is
a bug in the login or the search:

1. **The debug endpoint is on.** `GET /debug` prints
   the shop's configuration: the database path, the
   session timeout, and every user's payment token.
   Debug pages are useful while you build the shop and
   dangerous the moment it is reachable.
2. **The cart cookie is unpickled.** The shop stores
   your cart in a cookie, and when the cookie comes
   back it runs `pickle.loads` on it. Unpickling data
   from a visitor is running the visitor's code. In a
   real shop this hole is usually an outdated library
   with a published CVE. Here the same shape is a
   hand-rolled unsafe deserializer, because the lesson
   is the same either way: a component that runs
   untrusted input has to go.

## Break it

```bash
python labs/06-misconfiguration/break_it.py
```

The debug flag is flipped on, and the cart handler
unpickles the cookie. Prove it: open `/debug` with no
login at all, then send a pickle cart cookie that
creates a marker file — the shop runs your code.

## Fix it

Open `vulnmart/app.py`. First, the flag:

```python
DEBUG = False
```

With the flag off, `/debug` answers 404 to everyone.
Second, the cart handler — parse JSON, never unpickle:

```python
try:
    cart = json.loads(raw)
except (ValueError, TypeError):
    return _error(400, "bad_cart", "The cart cookie is not valid JSON")
```

JSON is data. Pickle is code. In a real shop, the
second half of this fix is a habit: check your
dependencies. An outdated library with a published CVE
is the same hole with a version number on it.
`pip-audit` lists the known vulnerabilities in your
installed packages.

The rule: **nothing debug ships turned on, and
nothing from a visitor is ever executed as code.**

## Check your work

```bash
python labs/06-misconfiguration/verify.py
```

`/debug` is 404, a JSON cart works, a pickle cart is
refused and the marker file is never created, and the
shop still works. If you get stuck,
`python labs/06-misconfiguration/fix_it.py` applies
the fix for you.

Next: [The audit](Capstone-The-Audit)
