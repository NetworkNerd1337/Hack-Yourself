# Lab 05 — Sensitive data exposure

The API returns everyone's data — including yours,
including the secrets.

## Goal

Prove that the shop hands out more than anyone asked
for, then make it return only what the caller needs.

## The concept, in plain language

Three places in the shop leak data nobody asked for:

1. **Your own record** (`GET /me`) returns the whole
   user row: the password hash, the internal notes, and
   the payment token. The page that shows your name
   only needs your name. Everything else is a secret
   the shop just handed to anyone who can read the
   response — including an attacker who stole a session
   in Lab 04, and a script injected in Lab 03.
2. **The login response** includes the password hash.
   The login only needs to say "you are in, and here is
   your session." The hash is never needed by the
   caller, so it should never leave the server.
3. **The session cookie** is set with no flags. Without
   HttpOnly, any JavaScript on the page can read it —
   including a script injected through the XSS hole in
   Lab 03. Without SameSite, another site can make your
   browser send it along with a forged request.

None of these is a dramatic break-in. That is the
point: sensitive data exposure is usually quiet. The
shop works fine. It just tells everyone too much, and
one day someone listens.

All three fixes live in `vulnmart/app.py`: the field
list in `me`, the response in `login`, and the cookie
flags where the session is set.

## Break it

```bash
python labs/05-sensitive-data/break_it.py
```

The script changes three things in `vulnmart/app.py`:
`/me` returns the whole user row, the login response
includes the password hash, and the session cookie is
set with no flags.

Prove it on the live stack. Log in as Alice and look
at what comes back:

```bash
curl -s -c cookies.txt -X POST http://127.0.0.1:8000/login \
  -d 'username=alice&password=alice-demo'
curl -s -b cookies.txt http://127.0.0.1:8000/me
```

The login response includes Alice's password hash. Her
record includes the hash, her internal notes ("flagged
once for a chargeback"), and her payment token. Now
look at the cookie:

```bash
curl -s -D - -o /dev/null -X POST http://127.0.0.1:8000/login \
  -d 'username=alice&password=alice-demo' | grep -i set-cookie
```

`session=...; Path=/` — no HttpOnly, no SameSite. Any
script on the page can read it.

> These payloads are for VulnMart on your own laptop
> only. Never point them at a real site.

## Fix it

Open `vulnmart/app.py`. First, `/me` — return only
the public fields:

```python
return {
    "id": user_row["id"],
    "username": user_row["username"],
    "full_name": user_row["full_name"],
    "email": user_row["email"],
    "role": user_row["role"],
}
```

Second, the login response — leave the hash out:

```python
response = JSONResponse(
    content={
        "ok": True,
        "username": row["username"],
        "role": row["role"],
    }
)
```

Third, the cookie — set the flags:

```python
response.set_cookie(
    "session",
    token,
    httponly=True,
    samesite="lax",
    path="/",
)
```

HttpOnly keeps JavaScript from reading the cookie, so
an injected script cannot steal the session.
SameSite=lax keeps other sites from sending the cookie
along with a forged request. There is deliberately no
Secure flag here: the lab runs on plain HTTP, and a
Secure cookie is never sent back over HTTP, so the shop
would stop working in a browser. On a real deployment
behind HTTPS, add `secure=True` — that is the flag that
keeps the cookie off the wire in plaintext.

The rule: **return only what the caller needs, and
mark what you return with the flags that protect it.**

## Check your work

```bash
python labs/05-sensitive-data/verify.py
```

The checks run against an in-memory store: `/me`
returns only public fields, the login response has no
password hash, the cookie carries HttpOnly and
SameSite, and the shop still works. If you get stuck,
`python labs/05-sensitive-data/fix_it.py` applies the
fix for you.

## What you learned

- Sensitive data exposure is quiet: the shop works,
  it just tells everyone too much.
- The fix is a field list, not a filter — decide what
  the caller needs and return exactly that.
- Cookie flags are a second layer: HttpOnly stops
  scripts reading the cookie, SameSite stops other
  sites sending it, Secure stops it travelling in
  plaintext. None of them replaces fixing the leak.
