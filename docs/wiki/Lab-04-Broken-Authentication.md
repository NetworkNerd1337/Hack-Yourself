# Lab 04 — Broken authentication

No lockout, sessions that never die, and any password
you like.

## The concept

Three things about this login are broken:

1. **No lockout.** A wrong password costs nothing, so
   you can guess as fast as the shop answers. Five
   wrong guesses, fifty, five thousand — the shop never
   notices. That is a brute-force attack.
2. **Sessions never expire.** The session token works
   forever. Steal one and it still opens the account
   next year. A session should die on its own, so a
   stolen one has a short life.
3. **No password policy.** The change-password endpoint
   accepts anything, including "123".

## Break it

```bash
python labs/04-broken-auth/break_it.py
```

The login stops checking the lockout, the session
check stops checking the expiry, and the password
change stops checking the strength. Prove it: guess
Bob's password wrong five times and the sixth try with
the right password still works — and change Bob's
password to "123" (then change it back).

## Fix it

Open `vulnmart/app.py`. The lockout, at the top of
`login`:

```python
locked_until = app.state.lockouts.get(username, 0)
if locked_until > time.time():
    return _error(429, "locked_out", "Too many failed logins — try again later")
```

Five failed logins lock the account for five minutes.
The lockout is per username, so one attacker's guesses
never lock out everyone else.

The expiry, in `_current_user`:

```python
if session["expires_at"] < time.time():
    del app.state.sessions[token]
    return None
```

Sessions live thirty minutes. A stolen token stops
working on its own.

The strength check, in `change_password`:

```python
ok, reason = check_password_strength(new_password)
if not ok:
    return _error(400, "weak_password", reason)
```

Twelve characters or more, with upper-case, lower-case,
and a digit.

The rule: **authentication must cost the attacker
something — guesses, time, and a password worth
guessing.**

## Check your work

```bash
python labs/04-broken-auth/verify.py
```

A correct login works, a session dies after its short
life, five bad logins lock the account and a sixth is
refused, another user's login still works, and "123"
is refused while a strong password is accepted. If you
get stuck, `python labs/04-broken-auth/fix_it.py`
applies the fix for you.

Next: [Lab 05 — Sensitive data exposure](Lab-05-Sensitive-Data)
