# Roadmap

Where Hack Yourself goes from here. Nothing here is
promised — it is a list of things worth doing, in no
particular order.

## Near term

- **A lab on CSRF.** A form that acts on a request with
  no token, and the fix that proves the request came
  from the shop's own page.
- **A lab on security headers.** Content-Security-Policy
  and friends, and what each one stops — including the
  second layer that would have blunted Lab 03.
- **A lab on file upload.** An avatar upload that
  accepts anything, and the allowlist that fixes it.
- **OWASP Juice Shop as the next step.** A guided "take
  what you learned here to Juice Shop" page, to make
  the handoff explicit.

## Longer term

- **A lab on SSRF.** The shop fetches a URL a user
  supplies, and the allowlist that keeps it from
  fetching the shop's own internals.
- **A lab on password storage.** Replace the demo
  SHA-256 storage with a salted slow hash, and show
  what changes — the fix Lab 02 and Lab 04 both point
  at but never make.
- **A lab on rate limiting the API.** The lockout in
  Lab 04 is per account; a global rate limit is the
  other half.
- **A lab on logging and detection.** The shop
  currently notices nothing. Log the failed logins and
  the injection attempts, and read the log back after
  the capstone.

## Out of scope

- Production hardening guides — this is a lab, not a
  deployment checklist.
- Real attack tooling — the labs use curl and small
  Python scripts on purpose. A learner who wants a
  scanner can take the concepts to one.
- A second reference app — one shop, well understood,
  beats two shops half understood.

Next: [Reading order](Reading-Order)
