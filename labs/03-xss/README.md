# Lab 03 — Cross-site scripting

The review box runs your JavaScript — in every other
visitor's browser.

## Goal

Prove that a review is code, not text, then make the
shop treat it as text.

## The concept, in plain language

A product page is HTML. The shop builds that page by
gluing the product, the reviews, and the markup
together into one string — and, like the SQL in Lab 02,
it cannot tell which part is the page and which part is
your words.

So when you write a review that says this:

```html
<script>alert("pwned")</script>
```

the page contains a real `<script>` tag, and every
visitor who opens that product page runs your
JavaScript in their browser — with their session, their
cookies, and their login. That is stored cross-site
scripting: stored, because the payload sits in the
database and fires for everyone who loads the page.

What can the script do? Anything the visitor can do:
read the page, make requests as them, and — before Lab
05 — read their session cookie straight out of the
browser. An alert box is the harmless demo. The real
version steals the session and hands it to the
attacker.

The hole lives in `vulnmart/app.py`, in
`product_page`: the review body is glued into the HTML
without escaping.

## Break it

```bash
python labs/03-xss/break_it.py
```

The script changes one thing in `vulnmart/app.py`: the
product page stops escaping review bodies.

Prove it on the live stack. Log in as Alice and post
the review:

```bash
curl -s -c cookies.txt -X POST http://127.0.0.1:8000/login \
  -d 'username=alice&password=alice-demo' >/dev/null
curl -s -b cookies.txt -X POST http://127.0.0.1:8000/products/1/reviews \
  -d 'rating=1&body=<script>alert("pwned")</script>'
```

Now open the product page and look at what came back:

```bash
curl -s http://127.0.0.1:8000/products/1 | grep -o '<script>alert("pwned")</script>'
```

There it is — a live script tag, served by the shop,
waiting for the next visitor. Open
http://127.0.0.1:8000/products/1 in a browser and the
alert fires.

> This payload is for VulnMart on your own laptop
> only. Never point it at a real site.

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
the page is built, not where the input arrives** —
input is stored once and shown in many places, and
escaping at the door means every one of those places
is covered.

Restart the API and post the review again: the page
now shows the literal text `<script>alert("pwned")
</script>` and nothing runs.

## Check your work

```bash
python labs/03-xss/verify.py
```

The checks run against an in-memory store: a normal
review still renders, the script review is stored, the
product page contains no raw script tag, and the
escaped text is visible instead. If you get stuck,
`python labs/03-xss/fix_it.py` applies the fix for you.

## What you learned

- Stored XSS is user input reaching a page as code,
  because the page and the input are glued together.
- The fix is output encoding: escape at the place the
  page is built, every time.
- An alert box is the demo. The real payload steals
  the session — which is why Lab 05's cookie flags
  matter, and why they are a second layer, not a fix.
