# Lab 01 — Broken access control

The admin page has no check, and any order belongs to
whoever asks for it.

## Goal

Prove that the shop never asks *who* you are before it
shows you something, then put the checks back.

## The concept, in plain language

Authentication answers "who are you?" Authorization
answers "are you allowed to do this?" This lab is about
the second question — and the shop's answer is that it
never asks it.

Two checks are missing:

1. **The admin page** (`GET /admin`) lists every user in
   the shop. It should answer only to an admin. It
   answers to anyone — including a visitor who never
   logged in at all.
2. **The order page** (`GET /orders/{id}`) shows an
   order. It should answer only to the customer who
   placed that order, or an admin. It answers to any
   logged-in user, for any order.

The first is missing authorization. The second is an
**insecure direct object reference** — an IDOR: the
order id in the URL is the only thing standing between
you and someone else's order, and the shop never checks
that the id is yours. IDORs are one of the most common
vulnerabilities in real shops, because the fix is a
check the developer has to remember on every endpoint
that takes an id.

Both checks live in `vulnmart/app.py`, in `admin` and
in `get_order`.

## Break it

```bash
python labs/01-broken-access-control/break_it.py
```

The script changes two things in `vulnmart/app.py`: the
admin page stops checking the role, and the order page
stops checking that the order belongs to the caller.

Prove it on the live stack. The admin page, with no
login at all:

```bash
curl -s http://127.0.0.1:8000/admin | head -5
```

You see the user list. Now log in as Alice and ask for
Bob's order — order 3 is his:

```bash
curl -s -c cookies.txt -X POST http://127.0.0.1:8000/login \
  -d 'username=alice&password=alice-demo' >/dev/null
curl -s -b cookies.txt http://127.0.0.1:8000/orders/3
```

You see Bob's order, his total, and his items. Alice
never placed that order. The shop did not ask.

> These payloads are for VulnMart on your own laptop
> only. Never point them at a real site.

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
that someone — or an admin.** Restart the API and try
again: the admin page answers 403 to Alice and 200 to
Carol, and order 3 answers 403 to Alice and 200 to Bob.

## Check your work

```bash
python labs/01-broken-access-control/verify.py
```

The checks run against an in-memory store: a visitor
gets 401 on the admin page, Alice gets 403, Carol gets
200, Alice gets 403 on Bob's order and 200 on her own,
and Carol can read any order. If you get stuck,
`python labs/01-broken-access-control/fix_it.py`
applies the fix for you.

## What you learned

- Authentication and authorization are different
  questions, and the second one is the one shops
  forget.
- An IDOR is an endpoint that trusts an id in the URL
  without checking it belongs to the caller.
- The fix is a check on every endpoint that serves
  something owned by someone — not just the ones that
  feel sensitive.
