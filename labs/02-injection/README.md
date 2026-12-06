# Lab 02 — Injection

The search box runs your SQL, and the login runs it too.

## Goal

Prove that user input reaches the database as code,
then make the database treat it as data.

## The concept, in plain language

Every time the shop asks the database a question, it
builds a sentence: "find the products whose name looks
like this." The question and the search words travel in
the same sentence — and the database cannot tell which
part is the question and which part is your words.

So when you search for this:

```
' OR '1'='1
```

the sentence becomes:

```sql
SELECT ... FROM products WHERE name LIKE '%' OR '1'='1' OR description LIKE '%'
```

`'1'='1'` is always true, so the database returns
every product. That is SQL injection: your input
changed the meaning of the query.

The login does the same thing, and the login is worse.
Its sentence is "find the user with this name and this
password." Search for this as the username, with any
password at all:

```
' OR '1'='1' --
```

and the sentence becomes:

```sql
SELECT ... FROM users WHERE username = '' OR '1'='1' --' AND password_hash = '...'
```

Everything after `--` is a comment, so the password
check never runs. The database returns the first user
it finds, and the shop logs you in as them — without
knowing any password.

Both holes live in `vulnmart/app.py`, in `search` and
in `login`. They are the same hole twice: the query comes
from gluing strings together.

## Break it

```bash
python labs/02-injection/break_it.py
```

The script changes two things in `vulnmart/app.py`: the
search and the login build their queries by gluing the
input into the SQL string.

Prove it on the live stack. The search first:

```bash
curl -s "http://127.0.0.1:8000/search?q=%27%20OR%20%271%27=%271" | python3 -c "import json,sys; print(len(json.load(sys.stdin)['results']), 'products')"
```

Eight products — the whole catalogue, for a search that
should match nothing. Now the login:

```bash
curl -s -c cookies.txt -X POST http://127.0.0.1:8000/login \
  -d "username=%27%20OR%20%271%27=%271%27%20--&password=anything"
curl -s -b cookies.txt http://127.0.0.1:8000/me
```

You are logged in as Alice, and you never knew her
password.

> These payloads are for VulnMart on your own laptop
> only. Never point them at a real site.

## Fix it

Open `vulnmart/app.py` and find `search`. Put the
parameterized query back:

```python
rows = store.query(
    "SELECT id, sku, name, description, price_cents, stock"
    " FROM products WHERE name LIKE ? OR description LIKE ?",
    ("%" + q + "%", "%" + q + "%"),
)
```

Then find `login` and do the same:

```python
rows = store.query(
    "SELECT id, username, role FROM users"
    " WHERE username = ? AND password_hash = ?",
    (username, hash_password(password)),
)
```

The `?` is a placeholder. The database receives the
query and the values separately, so the values can
never change the meaning of the query — a quote in the
input is just a quote in a string. That is the whole
fix, and it is the only fix that works: escaping,
blocklists, and "sanitizing" the input all have holes.
Parameters do not.

The rule: **never build SQL by gluing strings
together. Ever. On any endpoint. With any input.**

## Check your work

```bash
python labs/02-injection/verify.py
```

The checks run against an in-memory store: a normal
search still finds the Desk Lamp, the injection search
returns nothing, Alice still logs in with her real
password, and the bypass login is refused. If you get
stuck, `python labs/02-injection/fix_it.py` applies
the fix for you.

## What you learned

- SQL injection is input changing the meaning of a
  query, because the query and the input travel as one
  string.
- The fix is parameterized queries — the query and the
  values travel separately.
- The same hole in a login is worse than in a search:
  it hands you someone else's account.

## A note on the demo passwords

The shop stores passwords as unsalted SHA-256 so the
login query can be written the way this lab needs it —
the bypass only works when the password check happens
inside the SQL, and that needs a hash the attacker can
compute. That storage is itself weak, and a real shop
must use a salted slow hash (bcrypt, argon2, or
PBKDF2). Lab 04 covers what else is wrong with
authentication here; the storage is called out there
too. Do not copy this storage into a real app.
