# Capstone — The audit

A full pass over the shop finds all five vuln classes
still open in places. Fix them all.

## Goal

Audit VulnMart the way an attacker would, find every
hole, and close them — without breaking the shop.

## The story

It is the morning of the access review, and the shop
has five holes in it — one from each of the first five
labs, each in a different corner of the code:

1. The admin page does not check the role.
2. The search builds SQL by gluing strings.
3. The product page does not escape reviews.
4. The login does not lock out brute force.
5. Your record returns the whole user row.

None of them is new. All of them are the exact bugs
you already fixed, planted again where you might not
think to look. That is what an audit is: the same
checks, everywhere, even in the corners you already
visited.

## Break it

```bash
python capstone/break_it.py
```

The script plants the five bugs in `vulnmart/app.py`.

## The audit

Work through the shop the way the labs taught you.
For each of the five classes, find the hole and prove
it before you fix it:

- **Access control:** open `/admin` with no login.
  Ask for Bob's order as Alice.
- **Injection:** search for `' OR '1'='1`. Log in as
  `' OR '1'='1' --` with any password.
- **XSS:** post a review that says
  `<script>alert("pwned")</script>` and open the
  product page.
- **Authentication:** guess Bob's password wrong five
  times, then log in with the right one.
- **Sensitive data:** log in as Alice and read `/me`.
  Look at what the login response carries.

> These payloads are for VulnMart on your own laptop
> only. Never point them at a real site.

## Fix it

Fix each hole where it lives, the way its lab taught
you: the checks in `admin` and `get_order`, the
parameterized queries in `search` and `login`, the
escaping in `product_page`, the lockout in `login`,
and the field list in `me`. Then restart the API and
run every proof again — the attacks must fail, and
the shop must still work.

If you get stuck, `python capstone/fix_it.py` applies
all five fixes for you. Try it by hand first: the
audit is the skill, not the fix.

## Check your work

```bash
python capstone/verify.py
```

Nine checks: the admin page refuses Alice, the
injection search returns nothing, the bypass login is
refused, the script review is escaped, the brute force
locks out, your record leaks nothing — and the shop
still searches, logs in, and serves orders. If you get
stuck, `python capstone/fix_it.py` applies the fixes
for you.

## What you learned

- An audit is the same checks, everywhere — the bugs
  come back in the corners you already visited.
- Five small holes are worse than one big one: each
  one alone is a leak, and together they are a breach.
  The admin page plus the injection plus the session
  that never dies is how a real shop falls over.
- The fix is never one change. It is a habit: check
  authorization on every endpoint, parameterize every
  query, escape every output, lock out every guess,
  and return only what the caller needs.
