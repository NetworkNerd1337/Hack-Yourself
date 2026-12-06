# Lab 01 — Broken access control

The admin page has no check, and any order belongs to
whoever asks for it.

## The concept

Authentication answers "who are you?" Authorization
answers "are you allowed to do this?" This lab is about
the second question — and the shop's answer is that it
never asks it.

Two checks are missing:

1. **The admin page** (`GET /admin`) lists every user
   in the shop. It should answer only to an admin. It
   answers to anyone — including a visitor who never
   logged in at all.
2. **The order page** (`GET /orders/{id}`) shows an
   order. It should answer only to the customer who
   placed that order, or an admin. It answers to any
   logged-in user, for any order.

The second is an **insecure direct object reference**
— an IDOR: the order id in the URL is the only thing
standing between you and someone else's order, and the
shop never checks that the id is yours.

## Break it

```bash
python labs/01-broken-access-control/break_it.py
```

The admin page stops checking the role, and the order
page stops checking ownership. Prove it: open
`/admin` with no login at all, then log in as Alice
and ask for Bob's order — order 3 is his. You see it.

## Fix it

Open `vulnmart/app.py` and find `admin`. Put the checks
back at the top:

```python
user = _current_user(request)
if user is None:
    return _error(401, "unauthorized", "Log in first")
if user["role"] != "admin":
    return _error(403, "forbidden", "Admins only")
```

Then find `get_order` and put the ownership check back
after the order is loaded:

```python
owner = store.query(
    "SELECT username FROM users WHERE id = ?", (order["user_id"],)
)[0]
if user["role"] != "admin" and owner["username"] != user["username"]:
    return _error(403, "forbidden", "That order is not yours")
```

The rule: **every endpoint that shows something
belonging to someone must check that the caller is
that someone — or an admin.**

## Check your work

```bash
python labs/01-broken-access-control/verify.py
```

A visitor gets 401 on the admin page, Alice gets 403,
Carol gets 200, Alice gets 403 on Bob's order and 200
on her own, and Carol can read any order. If you get
stuck, `python labs/01-broken-access-control/fix_it.py`
applies the fix for you.

Next: [Lab 02 — Injection](Lab-02-Injection)
