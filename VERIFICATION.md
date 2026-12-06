# Verification

How this repo was verified, what was actually run, and
what was not.

## What was verified locally

- **The full pytest suite passes.** Run it with
  `python -m pytest tests/ -q`. The suite covers the
  shop's baseline behavior (healthy state, login,
  sessions, lockout, escaping, the cart), the structure
  of every lab (README, break_it.py, fix_it.py,
  verify.py), the docs (every wiki page exists, the
  Next chain is closed, every link resolves), and the
  workflows (both YAML files parse).
- **Every lab's drill was run by hand.** For each lab:
  `break_it.py` applied, `verify.py` fails with the
  expected failure, `fix_it.py` applied, `verify.py`
  passes, `reset-all.py` restores the repo. The
  capstone's five-bug drill was run the same way.
- **The app was smoke-tested live.** The FastAPI app was
  run directly (no Docker) and checked with real HTTP
  calls: health 200, eight products listed, search
  returns results, SQL injection returns nothing, the
  login bypass is refused, Alice is refused the admin
  page and Bob's order and allowed her own, the debug
  endpoint is 404.
- **Both workflow files parse as YAML.** Checked with
  `python -c 'import yaml; ...'` on both
  `.github/workflows/ci.yml` and
  `.github/workflows/wiki.yml`.
- **All pinned versions exist.** Every image tag and
  package version in this repo was checked against its
  registry or index before it was written in. See
  "Pinned versions" below.

## What was NOT verified here

- **The Docker Compose stack was never run.** This
  machine has no Docker daemon, and no container can
  start here at all (the seccomp filter blocks the
  namespace syscalls a container runtime needs — see
  the note in the repo's build records). The Dockerfile
  and compose file are written to the same pattern as
  the sibling series, which run the same shape of
  stack. The first live run should be Lab 00 on a
  machine with Docker, following the README's quick
  start.
- **The GitHub Actions runs were not observed.** CI
  and the wiki publish run on push; their status is
  visible in the repo's Actions tab after the first
  push.
- **The wiki publish was not observed.** The wiki's
  git repository does not exist until the first page is
  created in the Wiki tab on GitHub. If the publish
  workflow fails to clone the wiki, create any first
  page in the Wiki tab and re-run the workflow.

Example outputs in the lab READMEs are labelled as
examples. They show the shape of what you will see,
not a log captured from a run.

## Pinned versions

| Thing | Version | Where |
| --- | --- | --- |
| Python (Docker image) | python:3.13-slim | `services/Dockerfile` |
| Python (CI) | 3.12 | `.github/workflows/ci.yml` |
| FastAPI | 0.165.2 | `requirements.txt`, `services/requirements.txt` |
| Uvicorn | 0.55.0 | `requirements.txt`, `services/requirements.txt` |
| httpx | 0.29.0 | `requirements.txt`, `services/requirements.txt` |
| python-multipart | 0.0.34 | `requirements.txt`, `services/requirements.txt` |
| pytest | 9.2.0 | `requirements.txt` |
| PyYAML | 6.0.4 | `.github/workflows/ci.yml` (installed at run time) |
| actions/checkout | v7.0.1 | `.github/workflows/ci.yml`, `wiki.yml` |
| actions/setup-python | v6.1.0 | `.github/workflows/ci.yml` |

## How to re-verify

```bash
python -m pytest tests/ -q
python labs/reset-all.py
docker compose up -d
for _ in $(seq 1 30); do
  if curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
    echo "shop is up"
    break
  fi
  sleep 2
done
curl -s http://127.0.0.1:8000/products | python3 -m json.tool
```
