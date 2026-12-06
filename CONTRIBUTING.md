# Contributing

Contributions are welcome. This repo is a teaching
project: clarity matters more than cleverness, and every
change should be explainable to a learner who has never
attacked a web app before.

## The rules

- **No attribution to any AI assistant anywhere.** No
  credit lines in any file or commit message. The repo reads
  as Ryan's project.
- **No fixed series counts, no ordinals, no sequence
  language.** Each series stands alone — pick any one, in
  any order. Do not write "first/second/third", "the Nth
  lab", "after X", or "final" in repo wording.
- **Labs stay functional.** A lab is a thing a learner
  runs against the real shop, not a page to read. If a
  change does not change what a learner does, it probably
  belongs in the wiki, not a lab.
- **Lab only, always.** Every payload in this repo is for
  VulnMart on the learner's own laptop. Never add a
  payload, a target, or an instruction aimed at a real
  site. The defensive framing is not decoration — it is
  the point.
- **Demo credentials only.** Every credential in this repo
  is a throwaway demo value, labelled as such. Never
  commit a real secret, a real token, or a real password.
  Never use a real-looking card number: demo payment
  tokens are labelled `tok_demo_*`.
- **Pin versions.** Every pinned version must exist before
  it is written in — check the tag or the release first.

## How to propose a change

1. Fork the repo and open a branch.
2. Make the change, and run the tests:
   `python -m pytest tests/ -q`.
3. If the change touches a lab, run that lab's drill by
   hand: break, verify fails, fix, verify passes.
4. Open a pull request describing what a learner will
   notice differently.

## How to add a lab

A lab is a folder under `labs/` with a README, a
`break_it.py`, a `fix_it.py`, and a `verify.py`. Copy an
existing lab's structure — Lab 03 is the smallest
complete example. Add the lab to the README table, the
wiki (Home and a new page in `docs/wiki/`), and the lab
list in `tests/test_labs.py`. Every lab's verify must
prove two things: the attack fails, and the shop still
works.
