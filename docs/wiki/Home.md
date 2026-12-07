# Hack Yourself

Web app security, learned by breaking it. One small
shop, eight labs, one real thing broken and fixed in
each.

The reference app is **VulnMart**: a small online store
with real, patchable vulnerabilities: broken access
control, SQL injection, stored XSS, broken
authentication, sensitive data exposure, and a debug
endpoint left on next to an unsafe deserializer.
FastAPI and SQLite, Docker Compose, pure Python, runs
on any laptop.

VulnMart is this series' own practice app, written for
these labs and nothing else. When you are done, [OWASP
Juice Shop](https://owasp.org/www-project-juice-shop/) is a good place for further
practice.

**Lab only. Everything in this series runs against
VulnMart on your own laptop, and nothing else.** The
attacks are for this shop and nothing else. Never point
them at a real site, a real shop, or anyone else's
system. The point is defense: find it to fix it.

**Every credential and every payment token in this repo
is a demo value.** The seeded users, passwords, and
tokens are throwaway data for a lab on a laptop. They
protect nothing real.

## Quick start

```bash
git clone https://github.com/NetworkNerd1337/Hack-Yourself.git
cd Hack-Yourself
docker compose up -d
```

Wait for the shop (poll, do not guess), then log in as
Alice and prove it works:

```bash
for _ in $(seq 1 30); do
  if curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
    echo "shop is up"
    break
  fi
  sleep 2
done
curl -s -c cookies.txt -X POST http://127.0.0.1:8000/login \
  -d 'username=alice&password=alice-demo'
curl -s -b cookies.txt http://127.0.0.1:8000/me
```

Lab 00 walks through all of this in detail.

## The labs

| Lab | Title | What breaks |
| --- | --- | --- |
| 00 | [Setup](Lab-00-Setup) | Nothing (get the stack running) |
| 01 | [Broken access control](Lab-01-Broken-Access-Control) | The admin page stops checking the role, and any order belongs to whoever asks |
| 02 | [Injection](Lab-02-Injection) | The search and the login build SQL by gluing strings |
| 03 | [Cross-site scripting](Lab-03-XSS) | The product page stops escaping reviews |
| 04 | [Broken authentication](Lab-04-Broken-Authentication) | No lockout, sessions that never die, any password you like |
| 05 | [Sensitive data exposure](Lab-05-Sensitive-Data) | Your record returns the whole user row, and the cookie has no flags |
| 06 | [Misconfiguration and known vulns](Lab-06-Misconfiguration) | The debug endpoint is on, and the cart cookie is unpickled |
| Capstone | [The audit](Capstone-The-Audit) | All five vuln classes at once, on the morning of the access review |

## How a lab works

1. **Break it**: run the lab's `break_it.py`.
2. **See it fail**: attack it, with the exact commands
   in the lab README.
3. **Fix it**: edit the code, following the fix-it steps.
4. **Prove it**: run the lab's `verify.py`. All checks green
   means the lab is done, and every verify proves two
   things: the attack now fails, and the shop still works.
   The verify scripts run against an in-memory store, so
   they work without Docker.

Stuck? A lab's `fix_it.py` applies the fix for you. To undo
every lab's break at once: `python labs/reset-all.py`.

## Answers

**Spoiler warning.** Every lab folder has a `fix_it.py` that applies the finished fix for that lab, and `capstone/fix_it.py` fixes every fault in the capstone. They live on the `main` branch, not a separate one, and the repo's CI runs them.

Opening one gives away that lab's answer, and running one skips the exercise. `break_it.py` only sets up the fault, so it is safe to run. Each lab's README walks through its own steps, so reading ahead in a lab can give those away too.

Try each lab on your own first. Using these when you are truly stuck is fine.

## The series

This is one of six labs in the Application Platform Series. Same formula every time: one thing, built up lab by lab, on your laptop, for $0. Pick any of them, start at Lab 00, and go in order inside that repo. You don't need to have done the others first.

- [404 Not Found](https://github.com/NetworkNerd1337/404-Not-Found): APIs and backends with FastAPI (versioning, pagination, rate limits)
- [Lost in Transit](https://github.com/NetworkNerd1337/Lost-in-Transit): message queues with RabbitMQ (dead letters, retries, durability)
- [Cache Money](https://github.com/NetworkNerd1337/Cache-Money): caching with Redis (TTLs, stampedes, stale reads)
- [Trust No One](https://github.com/NetworkNerd1337/Trust-No-One): identity, auth and secrets with Keycloak and Vault
- **Hack Yourself** (this repo): web app security, attacking and then patching a vulnerable shop
- [Run It Again](https://github.com/NetworkNerd1337/Run-It-Again): configuration management with Ansible (idempotency, drift, roles)

More series live on the [Learning Labs](https://ryanthomashuff.com/learning-labs/) page.

Next: [Lab 00: Setup](Lab-00-Setup)
