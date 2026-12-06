# Lab 03 — Cross-site scripting

The review box runs your JavaScript — in every other
visitor's browser.

## The concept

A product page is HTML. The shop builds that page by
gluing the product, the reviews, and the markup
together into one string — and, like the SQL in Lab 02,
it cannot tell which part is the page and which part is
your words.

Write a review that says
`<script>alert("pwned")</script>` and the page contains
a real `<script>` tag. Every visitor who opens that
product page runs your JavaScript in their browser —
with their session, their cookies, and their login.
That is stored cross-site scripting: stored, because
the payload sits in the database and fires for everyone
who loads the page.

An alert box is the harmless demo. The real version
steals the session and hands it to the attacker.

## Break it

```bash
python labs/03-xss/break_it.py
```

The product page stops escaping review bodies. Prove
it: log in as Alice, post the script review, and open
the product page — the alert fires.

## Fix it

Open `vulnmart/app.py` and find `product_page`. Put
the escaping back on the review body:

```python
f' — {r["rating"]}/5<br>{escape_html(r["body"])}</li>'
```

`escape_html` turns `<` into `&lt;` and `>` into
`&gt;`, so the browser shows the text instead of
running it. The review still reads the same to a human
— it just is not code any more.

The rule: **escape everything the user wrote, every
time it goes into a page. The place to do it is where
the page is built, not where the input arrives.**

## Check your work

```bash
python labs/03-xss/verify.py
```

A normal review still renders, the script review is
stored, the product page contains no raw script tag,
and the escaped text is visible instead. If you get
stuck, `python labs/03-xss/fix_it.py` applies the fix
for you.

Next: [Lab 04 — Broken authentication](Lab-04-Broken-Authentication)
