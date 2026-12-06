# Lab 02 — Injection

The search box runs your SQL, and the login runs it too.

## The concept

Every time the shop asks the database a question, it
builds a sentence — and the question and the search
words travel in the same sentence. The database cannot
tell which part is the question and which part is your
words.

Search for `' OR '1'='1` and the sentence becomes a
query that is always true, so the database returns
every product. That is SQL injection: your input
changed the meaning of the query.

The login is worse. Log in as `' OR '1'='1' --` with
any password, and everything after `--` is a comment,
so the password check never runs. The shop logs you in
as the first user it finds, without knowing any
password.

## Break it

```bash
python labs/02-injection/break_it.py
```

The search and the login build their queries by gluing
the input into the SQL string. Prove it: the injection
search returns all eight products, and the bypass login
logs you in as Alice.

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
never change the meaning of the query. That is the
whole fix, and it is the only fix that works: escaping,
blocklists, and "sanitizing" the input all have holes.
Parameters do not.

The rule: **never build SQL by gluing strings
together. Ever. On any endpoint. With any input.**

## Check your work

```bash
python labs/02-injection/verify.py
```

A normal search still finds the Desk Lamp, the
injection search returns nothing, Alice still logs in
with her real password, and the bypass login is
refused. If you get stuck,
`python labs/02-injection/fix_it.py` applies the fix
for you.

## A note on the demo passwords

The shop stores passwords as unsalted SHA-256 so the
login query can be written the way this lab needs it.
That storage is itself weak, and a real shop must use
a salted slow hash (bcrypt, argon2, or PBKDF2). Lab 04
covers what else is wrong with authentication here.
Do not copy this storage into a real app.

Next: [Lab 03 — Cross-site scripting](Lab-03-XSS)
