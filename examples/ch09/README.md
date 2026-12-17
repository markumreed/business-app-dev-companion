# Expense command-line tool, v0.6 (Kestrel Ridge Outfitters, fictional)

Submit an expense line and see right away whether it needs manager approval (rule
7.2) and a receipt (rule 7.3). List an employee's lines with the status of each
line's approval request.

## Commands

    python expense_cli.py submit --employee E-114 --date 2027-04-12 \
        --category lodging --amount 462.13 --tax 37.87 --receipt
    python expense_cli.py list --employee E-114 --since 2027-04-01

## Requirements implemented

| Requirement | What it means |
| :--- | :--- |
| FR-1 | Lines of $500.00 or more are flagged |
| FR-2 | An approval request records the approver and the policy version |
| FR-3 | The submitter is told immediately |
| FR-4 | The receipt rule is reported |
| FR-5 | Lines are stored durably under unique IDs |
| NFR-2 | Amounts are exact to the cent |

## Behavior to know

- **The policy is read from `policy.json`.** That file is published by the Controller's
  office. If it can't be read, nothing is saved (exit code 3).
- **Invalid input is refused with exit code 2.** This covers an unknown employee and an
  amount or date in the wrong form.
- **Only U.S. dollars.** Other currencies arrive with rule 7.7.
- **Late claims aren't flagged yet.** Rule 7.6's handling of them hasn't been decided.

## Development

The program has no dependencies outside the Python 3.12 standard library. The
development tools are pinned in `requirements-dev.txt` (pytest 9.2.0 and Ruff 0.17.7,
the versions used for this book).

    uv run --no-project --python 3.12 --with pytest python -m pytest -q
    uvx ruff check .
