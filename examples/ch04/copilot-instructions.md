# Project context for AI assistants: Kestrel Ridge expense application (fictional case)

## What this project is
An internal application that checks employee expense lines against policy EP-7
and routes them for approval. Users: employees, approving managers, Accounts
Payable, internal audit.

## Rules that must not be changed without a recorded decision
- Policy readings are business decisions owned by the Controller (Renée Okafor). Never
  change a limit or a boundary operator (>, >=, <, <=) to make a test pass. If a reading
  is unclear, ask; do not guess.
- Open readings are marked `OPEN:` in comments. Do not resolve them in code.

## Conventions
- Python 3.12. Money is decimal.Decimal, never float.
- Each policy rule lives in one function named after its business question.
- Tests use pytest; expected values come from the policy text, not
  from running the code.

## When you suggest code
- Say which policy rule the change affects.
- List every command you want to run before running it. Never use
  sudo or --break-system-packages.
