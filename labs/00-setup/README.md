# Lab 00 — Setup

Get the shop running, and learn the ground rules.

## The ground rules

Read these before you touch anything. They are the
whole point of this series:

1. **Lab only.** Everything in this series runs against
   VulnMart, the shop in this repo, on your own laptop.
   The attacks are for this shop and nothing else. Never
   point them at a real site, a real shop, or anyone
   else's system — that is not learning, it is a crime,
   and it is not what this series teaches.
2. **Isolated.** The stack binds to 127.0.0.1 only. The
   shop is reachable from your laptop and nowhere else.
3. **Defensive.** Every lab ends with a fix. The point of
   finding a hole is closing it. If you can exploit it
   and you can patch it, you understand it.
4. **Demo data only.** Every user, password, and payment
   token in this repo is a throwaway demo value. The
   seeded passwords are `alice-demo`, `bob-demo`, and
   `carol-demo`. They protect nothing real.

## Goal

Start the shop, log in, and prove the whole flow works.

## Setup

```bash
git clone https://github.com/NetworkNerd1337/Hack-Yourself.git
cd Hack-Yourself
docker compose up -d
```

Wait for the shop (poll, do not guess):

```bash
for _ in $(seq 1 30); do
  if curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
    echo "shop is up"
    break
  fi
  sleep 2
done
```

For the verify scripts and the tests, you also need a
virtualenv — the tests run against the shop code
directly, with no Docker:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Prove it works

List the products:

```bash
curl -s http://127.0.0.1:8000/products | python3 -m json.tool
```

You should see eight products. Log in as Alice:

```bash
curl -s -c cookies.txt -X POST http://127.0.0.1:8000/login \
  -d 'username=alice&password=alice-demo'
curl -s -b cookies.txt http://127.0.0.1:8000/me
```

You should see Alice's record — and only her public
fields. (Lab 05 is about the version of this that
leaks.) Look at the shop in a browser too:
http://127.0.0.1:8000/ — the home page lists the
products, and each product page shows its reviews.

## The demo accounts

| User | Password | Role |
| --- | --- | --- |
| alice | alice-demo | customer |
| bob | bob-demo | customer |
| carol | carol-demo | admin |

Carol is the admin. Alice has orders 1 and 2; Bob has
order 3. You will use all three accounts across the
labs.

## Check your work

```bash
python labs/00-setup/verify.py
```

It checks the health endpoint, the product list, the
search, a login, and that the Compose file publishes
nothing but 127.0.0.1 ports.
