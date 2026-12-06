# Lab 05 — Sensitive data exposure

The API returns everyone's data — including yours,
including the secrets.

## The concept

Three places in the shop leak data nobody asked for:

1. **Your own record** (`GET /me`) returns the whole
   user row: the password hash, the internal notes, and
   the payment token. The page that shows your name
   only needs your name.
2. **The login response** includes the password hash.
   The login only needs to say "you are in, and here is
   your session."
3. **The session cookie** is set with no flags. Without
   HttpOnly, any JavaScript on the page can read it —
   including a script injected through the XSS hole in
   Lab 03. Without SameSite, another site can make your
   browser send it along with a forged request.

None of these is a dramatic break-in. That is the
point: sensitive data exposure is usually quiet. The
shop works fine. It just tells everyone too much.

## Break it

```bash
python labs/05-sensitive-data/break_it.py
```

`/me` returns the whole user row, the login response
includes the password hash, and the session cookie is
set with no flags. Prove it: log in as Alice and read
`/me` — the hash, the internal notes, and the payment
token are all there.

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

Second, the login response — leave the hash out.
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
Secure cookie is never sent back over HTTP. On a real
deployment behind HTTPS, add `secure=True`.

The rule: **return only what the caller needs, and
mark what you return with the flags that protect it.**

## Check your work

```bash
python labs/05-sensitive-data/verify.py
```

`/me` returns only public fields, the login response
has no password hash, the cookie carries HttpOnly and
SameSite, and the shop still works. If you get stuck,
`python labs/05-sensitive-data/fix_it.py` applies the
fix for you.

Next: [Lab 06 — Misconfiguration and known vulns](Lab-06-Misconfiguration)
