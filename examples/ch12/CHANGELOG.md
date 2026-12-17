# Changelog: Kestrel Ridge expense application (fictional)

## v1.1 (May 4, 2027): CR-12

Requirement change (approved by Renée Okafor, Controller):

- EP-7 rev. 2027-04-30 takes effect for expenses dated on or after July 1, 2027.
  - CR-12(a): regional directors' own lines need approval at $750.00 or more.
  - CR-12(b): client entertainment needs approval at any amount.
  - A10: regional directors' lines are approved by the Controller (E-101).
- Each policy revision applies from its effective date (decided April 28). Lines dated
  before July 1 are decided by EP-7 rev. 2027-03-22, unchanged.

Refactoring (no change in behavior; v1.0's 24 tests pass with two setup lines changed):

- `ExpensePolicy.requires_approval` receives the line and the employee
  as well as the total.
- The approver is chosen by `ExpensePolicy.approver_for` instead of in `open_request`.
- Policy revisions are kept as a folder of files; `EXPENSE_POLICY`
  now names that folder.

Fixed:

- A line needing approval from someone with no approver on record is refused with a
  message. In v1.0 it raised an unhandled `ValueError`, which stopped the command
  line with a traceback.

Deployment: point `EXPENSE_POLICY` at the `policies` folder.
