# The shop

VulnMart is one FastAPI app and one SQLite database.
Everything the labs touch is in `vulnmart/app.py`,
about four hundred lines, every endpoint in one place,
so a learner can hold the whole shop in their head.

## The pieces

| Piece | File | What it does |
| --- | --- | --- |
| The app | `vulnmart/app.py` | Every route: the shop, the search, the login, the admin page, the orders, the reviews, the debug page, the cart |
| The store | `vulnmart/store.py` | SQLite: users, products, orders, order items, reviews |
| The security helpers | `vulnmart/security.py` | Password hashing, session tokens, HTML escaping, the password policy |
| The seed data | `data/seed.json` | Three demo users, eight products, three orders, two reviews |
| The stack | `docker-compose.yml` | One service: the shop on 127.0.0.1:8000 |

## The endpoints

| Endpoint | What it does | Lab |
| --- | --- | --- |
| `GET /` | The shop home page | none |
| `GET /health` | Health check | 00 |
| `GET /products` | The product list, as JSON | none |
| `GET /products/{id}` | A product page, with reviews | 03 |
| `GET /search?q=` | Search by name or description | 02 |
| `POST /login` | Log in, get a session cookie | 02, 04, 05 |
| `POST /logout` | Log out, clear the session | none |
| `GET /me` | Your own record | 05 |
| `GET /admin` | The admin page | 01 |
| `GET /orders/{id}` | One order | 01 |
| `POST /products/{id}/reviews` | Post a review | 03 |
| `POST /account/password` | Change your password | 04 |
| `GET /debug` | The debug page, off by default | 06 |
| `GET /cart` | Read the cart cookie | 06 |

## Sessions

Sessions live in memory on the app, in a dict keyed by
a random token. The token travels in a cookie called
`session`. A session lasts thirty minutes; five failed
logins lock an account for five minutes. Restarting the
shop wipes every session. That is fine for a lab, and
it is also why the verify scripts use short timeouts.

## The demo data

Three users: Alice and Bob are customers, Carol is the
admin. Alice has orders 1 and 2; Bob has order 3.
Eight products, VM-1001 to VM-1008. Two seeded
reviews. Every password is a demo value, `alice-demo`,
`bob-demo`, `carol-demo`, and every payment token is
labelled `tok_demo_*`. They protect nothing real.

## What the shop is not

It is not a real shop. It has no payments, no shipping,
no email, and no JavaScript framework. The pages are
plain HTML built in Python, so a learner can see
exactly where the escaping happens (and where it
doesn't). The database is SQLite in one file. The
point is the vulnerabilities, not the storefront.

Next: [The topology](The-Topology)
