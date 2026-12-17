# Handoff: Kestrel Ridge expense application (fictional), v1.7.1

For a developer who will maintain the application and hasn't seen it before. Written
July 28, 2027 by Kofi Asante and the reader, and tested the same day by Hollis Grant,
who set the application up from it on a laptop. It goes at the repository's root.

## What it does

Employees check each expense line against policy EP-7 before they submit it. Lines that
need approval go to the approver, and every decision is recorded with the policy
revision that applied. A pilot with field sales runs August 2 to September 24, 2027.

## Version

v1.7.1, released July 9, 2027. `CHANGELOG.md` lists every release. `VERSION` in
`expense_app/web_app.py` is what the health check reports.

## Set it up and test it

Python 3.12, from the repository's root. Install in two steps: `requirements.txt` pins
each package by its hash, and pip then asks for a hash on every line it installs.

    python -m pip install --require-hashes -r requirements.txt
    python -m pip install -r requirements-dev.txt
    python -m pytest -q          # 263 tests, under a minute
    ruff check . && ruff format --check .

The server needs the settings `expense_app/config.py` lists; `RUNBOOK.md` says where
they are kept. Then run `python -m expense_app.serve`.

## Where things are

- `expense_app/policy.py`: EP-7's rules. Renée Okafor decides what they mean.
- `policies/`: one file for each revision of EP-7, the policy's whole history.
- `expense_app/services.py`: the one path every page and command takes to a decision.
- `expense_app/storage.py` and `expense_app/migrations.py`: the records and their
  tables.
- `expense_app/web_app.py`, `expense_app/web_pages.py`, `expense_app/approver_pages.py`:
  the pages.
- `expense_app/accounts.py`, `expense_app/limits.py`, `expense_app/access.py`: sign-in,
  the limit on failed sign-ins, and who may do what.
- `expense_app/explain.py`: explanations for approvers, checked before anyone sees them.
- `expense_app/nightly_import.py` and `expense_app/rates.py`: the card feed and exchange
  rates.
- `RUNBOOK.md`: deploying, backups, and what to do when something fails.
- `Dockerfile` and `.github/workflows/release.yml`: how a release is built.
- `decisions/`: why things are as they are (0001 build, not buy; 0002 the export before
  rollout).

## Rules that are easy to break

- Money is `Decimal`, never `float`.
- A change to the policy is a new file in `policies/`, never an edit to an old one:
  every approval records the revision that applied, so the old files are evidence.
- An expense's dates are dates at headquarters (America/Denver), whatever the server's
  clock says.
- The rules decide. An explanation never does, and one that fails a check is replaced by
  the template.
- No personal data in logs. Company data goes only into tools the company has approved
  (Hollis Grant and Elena Vargas, June 18).

## Open questions and known limits

- No export yet: Accounts Payable types approved lines (US-4, planned as v1.8; R-12).
- Pilot passwords, not the company sign-in (R-3).
- No one decides for an approver who is away (R-8; Renée Okafor).
- Rule 7.6 says nothing about late claims (Renée Okafor).
- One server (R-9); a restore can lose up to an hour of typed lines (R-10).
- Card lines as drafts to confirm waits for the pilot's count of card and typed lines.

## Who to ask

What a rule means: Renée Okafor. The audit record: Elena Vargas. Accounts Payable:
Marcus Lindqvist. Servers, settings, and backups: Hollis Grant. The code: Kofi Asante.
