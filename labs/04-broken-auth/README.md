# Lab 04 — Broken authentication

No lockout, sessions that never die, and any password
you like.

## Goal

Prove that the shop lets you guess forever, keeps you
logged in forever, and accepts "123" as a password —
then fix all three.

## The concept, in plain language

Authentication is the login, and three things about
this login are broken:

1. **No lockout.** A wrong password costs nothing, so
   you can guess as fast as the shop answers. Five
   wrong guesses, fifty, five thousand — the shop never
   notices. That is a brute-force attack, and it works
   against every account with a guessable password.
2. **Sessions never expire.** The session token the
   shop hands you at login works forever. Steal one —
   from a shared computer, a log file, an old browser —
   and it still opens the account next year. A session
   should die on its own, so a stolen one has a short
   life.
3. **No password policy.** The change-password endpoint
   accepts anything, including "123". A password nobody
   can guess is the first line of defence; a password
   of "123" is no defence at all.

All three fixes live in `vulnmart/app.py`: the lockout
check at the top of `login`, the expiry check in
`_current_user`, and the strength check in
`change_password`.

## Break it

```bash
python labs/04-broken-auth/break_it.py
```

The script changes three things in `vulnmart/app.py`:
the login stops checking the lockout, the session
check stops checking the expiry, and the password
change stops checking the strength.

Prove it on the live stack. Guess wrong, five times,
for Bob:

```bash
for i in 1 2 3 4 5; do
  curl -s -o /dev/null -w "%{http_code} " -X POST http://127.0.0.1:8000/login \
    -d 'username=bob&password=wrong-password'
done
echo
```

Five 401s — and the sixth try, with the right
password, still works:

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://127.0.0.1:8000/login \
  -d 'username=bob&password=bob-demo'
```

No lockout, no delay, no consequence. Now the
password:

```bash
curl -s -c cookies.txt -X POST http://127.0.0.1:8000/login \
  -d 'username=bob&password=bob-demo' >/dev/null
curl -s -b cookies.txt -X POST http://127.0.0.1:8000/account/password \
  -d 'new_password=123'
```

Accepted. Bob's password is now "123" — change it
back before you move on:

```bash
curl -s -b cookies.txt -X POST http://127.0.0.1:8000/account/password \
  -d 'new_password=bob-demo'
```

> These payloads are for VulnMart on your own laptop
> only. Never point them at a real site.

## Fix it

Open `vulnmart/app.py`. First, the lockout, at the
top of `login`:

```python
locked_until = app.state.lockouts.get(username, 0)
if locked_until > time.time():
    return _error(429, "locked_out", "Too many failed logins — try again later")
```

Five failed logins lock the account for five minutes.
The lockout is per username, so one attacker's guesses
never lock out everyone else.

Second, the expiry, in `_current_user`:

```python
if session["expires_at"] < time.time():
    del app.state.sessions[token]
    return None
```

Sessions live thirty minutes. A stolen token stops
working on its own.

Third, the strength check, in `change_password`:

```python
ok, reason = check_password_strength(new_password)
if not ok:
    return _error(400, "weak_password", reason)
```

Twelve characters or more, with upper-case, lower-case,
and a digit. The rule: **authentication must cost the
attacker something — guesses, time, and a password
worth guessing.**

## Check your work

```bash
python labs/04-broken-auth/verify.py
```

The checks run against an in-memory store with short
timeouts so the drill runs fast: a correct login works,
a session dies after its short life, five bad logins
lock the account and a sixth is refused, another user's
login still works, and "123" is refused while a strong
password is accepted. If you get stuck,
`python labs/04-broken-auth/fix_it.py` applies the fix
for you.

## What you learned

- A login with no lockout is a login you can brute
  force for free. Five failures and a lockout changes
  the economics completely.
- A session token must expire. A token that never dies
  is a key that never stops working.
- A password policy is the first line of defence, and
  it belongs on the server — the browser will happily
  send "123" if nothing stops it.

## A note on the demo passwords

The seeded passwords (`alice-demo`, `bob-demo`,
`carol-demo`) are weak by any real standard, and the
shop stores them as unsalted SHA-256. Both are
deliberate and both are labelled: the seed needs
passwords a learner can type, and the login query in
Lab 02 needs a hash the SQL can compute. A real shop
stores passwords with a salted slow hash (bcrypt,
argon2, or PBKDF2) and never lets a demo password near
a real account. The storage is the one weakness in this
series that no lab fixes — the wiki's Going Deeper page
covers what proper storage looks like.
