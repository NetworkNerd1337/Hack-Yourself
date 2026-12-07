# FAQ

**Do I need Docker?**
Yes, for the live stack: the shop runs in a container.
The verify scripts and the tests do not need it; they
run against an in-memory store.

**Do I need to know web security already?**
No. Lab 00 assumes nothing, and each lab explains the
concept in plain language before it breaks anything.
Some Python helps.

**How long does a lab take?**
About 30 to 45 minutes each. The capstone takes a bit
longer; it is five bugs at once.

**Is this legal?**
Attacking VulnMart on your own laptop is legal. It is
your shop, your data, your machine. Attacking a real
site without permission is not. The labs say so in
every README, and Lab 00 states the ground rules up
front.

**Why not OWASP Juice Shop?**
Juice Shop is the standard vulnerable shop, and it is
the place to go deeper after this series, see the
Roadmap. But Juice Shop is a big bundled app: you can
attack it, you cannot patch it in a lab. VulnMart is
small and written for this series, so every lab can do
the full loop: exploit it, patch the actual code, and
prove the attack fails.

**Where do I go after this series?**
OWASP Juice Shop, for a bigger target with a much
larger challenge set. Then the OWASP Top 10 itself,
this series covers seven of the ten, and the Juice Shop
challenges cover the rest. The Roadmap lists the
follow-on labs planned for this repo.

**What if I break something I cannot fix?**
Run the lab's `fix_it.py`, or `python labs/reset-all.py`
to restore the whole shop. `docker compose down -v`
wipes the database and starts fresh from the seed.

**Where do I start?**
Lab 00, then the labs. The capstone pulls the other
labs together.

**How much RAM do I need?**
Almost none. The shop is one small Python app and a
SQLite file, any laptop runs it.

Next: [Glossary](Glossary)
