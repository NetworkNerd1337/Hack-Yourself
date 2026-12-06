# Reading order

Start at Lab 00 and work through the labs in order —
each one assumes the shop is in its correct state, so
run `python labs/reset-all.py` if you jumped around.

1. [Lab 00 — Setup](Lab-00-Setup): the ground rules,
   the stack, the demo accounts.
2. [Lab 01 — Broken access control](Lab-01-Broken-Access-Control):
   the check the shop forgot.
3. [Lab 02 — Injection](Lab-02-Injection): the query
   that runs your words.
4. [Lab 03 — Cross-site scripting](Lab-03-XSS): the
   page that runs your words.
5. [Lab 04 — Broken authentication](Lab-04-Broken-Authentication):
   the login that costs nothing.
6. [Lab 05 — Sensitive data exposure](Lab-05-Sensitive-Data):
   the shop that tells everyone too much.
7. [Lab 06 — Misconfiguration and known vulns](Lab-06-Misconfiguration):
   the debug page and the component that runs code.
8. [Capstone — The audit](Capstone-The-Audit): all five
   vuln classes at once.

After the capstone, read [The shop](The-Shop) and
[The topology](The-Topology) for the full picture of
what you broke, then [OWASP Juice Shop](https://owasp.org/www-project-juice-shop/)
for a bigger target — the Roadmap explains the
handoff.

If you only have time for one lab, do Lab 02: injection
is the vulnerability that shows up everywhere else,
and the parameterized query is the fix that shows up
everywhere too.

Next: [Contents](Contents)
