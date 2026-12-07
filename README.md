# Hack Yourself

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.165-009688)
![License](https://img.shields.io/badge/License-Apache--2.0-blue)

Web app security, learned by breaking it. One small
shop, eight labs, one real thing broken and fixed in
each.

The reference app is **VulnMart**: a small online store
with real, patchable vulnerabilities: broken access
control, SQL injection, stored XSS, broken
authentication, sensitive data exposure, and a debug
endpoint left on next to an unsafe deserializer. FastAPI
and SQLite, Docker Compose, pure Python, runs on any
laptop. Each lab breaks one thing about how web security
works (the check, the query, the escaping, the lockout,
the field list, the flag) and you fix it, then prove it
with a script.

VulnMart is this series' own practice app, written for
these labs and nothing else. Because it is small, you can
patch the real code and prove the attack fails. When you
are done, [OWASP Juice Shop](https://owasp.org/www-project-juice-shop/)
is a good place for further practice.

**Lab only. Everything in this series runs against
VulnMart on your own laptop, and nothing else.** The
attacks are for this shop and nothing else. Never point
them at a real site, a real shop, or anyone else's
system. The point is defense: find it to fix it.

**Every credential and every payment token in this repo
is a demo value.** The seeded users, passwords, and
tokens are throwaway data for a lab on a laptop. They
protect nothing real, and Lab 04 is about exactly
that distinction.

## Quick start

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

Then log in as Alice and prove the shop works:

```bash
curl -s -c cookies.txt -X POST http://127.0.0.1:8000/login \
  -d 'username=alice&password=alice-demo'
curl -s -b cookies.txt http://127.0.0.1:8000/me
```

Lab 00 walks through all of this in detail.

For the verify scripts and the tests:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## The labs

| Lab | Title | What breaks |
| --- | --- | --- |
| 00-setup | Setup | Nothing (get the stack running) |
| 01-broken-access-control | Broken access control | The admin page stops checking the role, and any order belongs to whoever asks |
| 02-injection | Injection | The search and the login build SQL by gluing strings |
| 03-xss | Cross-site scripting | The product page stops escaping reviews |
| 04-broken-auth | Broken authentication | No lockout, sessions that never die, any password you like |
| 05-sensitive-data | Sensitive data exposure | Your record returns the whole user row, and the cookie has no flags |
| 06-misconfiguration | Misconfiguration and known vulns | The debug endpoint is on, and the cart cookie is unpickled |
| capstone | The audit | All five vuln classes at once, on the morning of the access review |

## How a lab works

```mermaid
flowchart LR
    classDef charcoal fill:#1A1A1A,stroke:#C9A86A,color:#F5F1E8
    classDef green fill:#1A1A1A,stroke:#4ADE80,color:#4ADE80
    classDef bronze fill:#1A1A1A,stroke:#C9A86A,color:#C9A86A
    classDef blue fill:#1A1A1A,stroke:#38BDF8,color:#38BDF8
    A[Break it]:::green --> B[See it fail]:::blue
    B --> C[Fix it]:::bronze
    C --> D[Prove it]:::green
    D -->|verify.py green| A
    class A,B,C,D charcoal
```

1. **Break it**: run the lab's `break_it.py`. It changes one
   small piece of the shop, the way a real mistake would.
2. **See it fail**: attack it, with the exact commands in
   the lab README. Every lab shows the payload.
3. **Fix it**: edit the code, following the fix-it steps.
4. **Prove it**: run the lab's `verify.py`. All checks green
   means the lab is done, and every verify proves two
   things: the attack now fails, and the shop still works.
   The verify scripts run against an in-memory store, so
   they work without Docker.

Stuck? A lab's `fix_it.py` applies the fix for you, try it by
hand first. To undo every lab's break at once:
`python labs/reset-all.py`.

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

## The shop at a glance

| Thing | Value | Notes |
| --- | --- | --- |
| Users | `alice`, `bob`, `carol` | Passwords `alice-demo`, `bob-demo`, `carol-demo` |
| Admin | `carol` | The only admin |
| Orders | 1 and 2 belong to Alice, 3 belongs to Bob | The IDOR in Lab 01 |
| Products | 8 demo products | VM-1001 to VM-1008 |
| Session lifetime | 30 minutes | Lab 04 |
| Lockout | 5 failed logins, 5 minutes | Lab 04, per username |
| Password policy | 12+ chars, upper, lower, digit | Lab 04 |

The shop is small on purpose: one app, one database,
every vulnerability in the code you can read. The
database is SQLite; the sessions live in memory; the
cart is a cookie. The labs change the app, not the
data, `labs/reset-all.py` puts the code back, and
`docker compose down` wipes the database and starts
fresh from the seed.

## FAQ

**Do I need Docker?**
Yes, for the live stack: the shop runs in a container.
The verify scripts and the tests do not need it; they
run against an in-memory store.

**Do I need to know web security already?**
No. Lab 00 assumes nothing, and each lab explains the
concept in plain language before it breaks anything.
Some Python helps.

**How long does a lab take?**
About 30 to 45 minutes each. The capstone takes a bit longer; it
is five bugs at once.

**Is this legal?**
Attacking VulnMart on your own laptop is legal. It is
your shop, your data, your machine. Attacking a real
site without permission is not. The labs say so in
every README, and Lab 00 states the ground rules up
front.

**Why not OWASP Juice Shop?**
Juice Shop is the standard vulnerable shop, and the
wiki points at it as the place to go deeper after this
series. But Juice Shop is a big bundled app: you can
attack it, you cannot patch it in a lab. VulnMart is
small and written for this series, so every lab can do
the full loop: exploit it, patch the actual code, and
prove the attack fails.

**What if I break something I cannot fix?**
Run the lab's `fix_it.py`, or `python labs/reset-all.py` to
restore the whole shop. `docker compose down` wipes
the database and starts fresh from the seed.

**Where do I start?**
Lab 00, then the labs. The capstone pulls the other labs
together.

## License

Apache-2.0. See [LICENSE](LICENSE).
