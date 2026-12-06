# Lab 00 — Setup

Get the shop running, and learn the ground rules.

## The ground rules

Read these before you touch anything. They are the
whole point of this series:

1. **Lab only.** Everything in this series runs against
   VulnMart, the shop in this repo, on your own laptop.
   The attacks are for this shop and nothing else. Never
   point them at a real site, a real shop, or anyone
   else's system.
2. **Isolated.** The stack binds to 127.0.0.1 only. The
   shop is reachable from your laptop and nowhere else.
3. **Defensive.** Every lab ends with a fix. The point of
   finding a hole is closing it.
4. **Demo data only.** Every user, password, and payment
   token in this repo is a throwaway demo value.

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
virtualenv:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Prove it works

List the products — you should see eight. Log in as
Alice — you should see her record, and only her public
fields:

```bash
curl -s http://127.0.0.1:8000/products | python3 -m json.tool
curl -s -c cookies.txt -X POST http://127.0.0.1:8000/login \
  -d 'username=alice&password=alice-demo'
curl -s -b cookies.txt http://127.0.0.1:8000/me
```

## The demo accounts

| User | Password | Role |
| --- | --- | --- |
| alice | alice-demo | customer |
| bob | bob-demo | customer |
| carol | carol-demo | admin |

Carol is the admin. Alice has orders 1 and 2; Bob has
order 3.

## Check your work

```bash
python labs/00-setup/verify.py
```

Next: [Lab 01 — Broken access control](Lab-01-Broken-Access-Control)
