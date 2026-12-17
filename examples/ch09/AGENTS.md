# AGENTS.md: expense tool v0.6 (Kestrel Ridge Outfitters, fictional)

Read README.md first. Each rule below came out of a reviewed change and names the
check that catches a break. A rule with no check depends on the reviewer.

## After every change, run

- `ruff check .` and `ruff format --check .`
- `python -m pytest -q`: every test must pass

## Never, without a recorded decision

- **Edit or delete a test to make it pass.** Tests encode agreed behavior.
  Check: reviewers read every change to a `test_*.py` file first.
- **Add a dependency.** v0.6 uses the standard library only. Ask; pin what is
  approved. Check: reviewers read every change to `requirements-dev.txt`.
- **Accept a date in any form but YYYY-MM-DD** (decision of April 8).
  Check: `test_date_in_another_form_is_rejected`.
- **Change what the submitter sees.** The wording was agreed for FR-3.
  Check: the FR-1 to FR-4 tests in `test_cli.py`.
- **Compare an amount with a number in code.** Ask the policy instead, as in
  `policy.requires_approval(expense)`. Check: none yet.

## Scope

- Change only the files the task names. Before touching another file, say which
  and why.
- For a change to more than one file, show a plan and wait for approval.
