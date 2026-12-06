# Troubleshooting

## The shop does not start

Check the container is running and healthy:

```bash
docker compose ps
docker compose logs web | tail -20
```

If the port is taken, something else is already on
8000. Stop it, or change the published port in
`docker-compose.yml` — but keep it on 127.0.0.1.

## The health endpoint never answers

Wait longer — then check the logs. The shop starts
fast; if it does not answer after a minute, the
container is failing to start, and the logs say why.

## Login works with curl but not in the browser

The session cookie is HttpOnly, which is correct — but
if you changed the cookie flags while working on Lab
05, check you did not add `secure=True` while the shop
runs on plain HTTP. A Secure cookie is never sent back
over HTTP, so the browser never logs in. Lab 05
explains why the flag is off here.

## I locked myself out

Five failed logins lock an account for five minutes.
Wait it out, or restart the shop — sessions and
lockouts live in memory, so a restart clears them.

## I changed a password and forgot it

The password change in Lab 04 writes to the database.
Restarting the shop does not restore it. Wipe the
database and start fresh:

```bash
docker compose down -v
docker compose up -d
```

## A verify script fails after I ran it once

The verify scripts build their own in-memory store,
so they never touch your live database. If one fails,
read the `[FAIL]` line — it names the check and what
it got. Run the lab's `fix_it.py` and try again.

## I broke the shop code and cannot fix it

```bash
python labs/reset-all.py
```

That puts every lab's code back to its correct state.
If the database is also in a strange state,
`docker compose down -v` reseeds it.

## The tests fail on my machine

```bash
python -m pytest tests/ -q
```

Read the failure. The most common cause is a
break_it.py left applied in the repo: run
`python labs/reset-all.py` first, then run the tests
again.

Next: [FAQ](FAQ)
