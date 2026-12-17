# Changelog: Kestrel Ridge expense application (fictional)

## v1.2 (May 10, 2027): consolidated test suite and invalid input

Fixed (found by tests written before the fixes, May 5-7; 13 of the 15 failed on v1.1):

- The web form refuses an amount that is not a plain number, such as `$42.00`, `1,250.00`, `NaN`, or
  `1E+3`, with a message an employee can act on. v1.1 answered `[<class 'decimal.ConversionSyntax'>]`
  for some and saved `1E+3` as 1000.00.
- An amount with more than two decimal places is refused in words.
- A missing or blank field is named ("Not saved: missing date"). v1.1 said "Not saved: 'date'".
- The web form records the day a line is submitted, so a line dated after that day is refused
  (Renée Okafor, May 7). v1.1 saved such lines.

Tests:

- The suite is organized by level and by oracle. `plan.py` is the test plan: 25 cases, each with the
  technique that chose it and the decision its expected outcome comes from.
- New: `test_invalid_input.py` (15 tests); `test_approval_record.py` (6 tests, adopted from an
  assistant's suite after each expected outcome was checked); `test_properties.py` (4 properties).
  90 tests in all.
- The two tests of rejected assistant code (Chapters 11 and 12) no longer run with the application's
  suite. They stay with the evidence for those reviews.

Known gaps, recorded May 7 (not defects in v1.2; decisions are needed or pending):

- Rules 7.4 (meals) and 7.5 (alcohol) are not checked by the application. Accounts Payable keeps
  reviewing them by hand during the pilot.
- Rule 7.6 (late claims) is not enforced; its handling is still undecided.
- Staff with no approver on record keep paper approval for lines that need it; the application
  refuses such lines with a message.

## v1.1 (May 4, 2027): CR-12

Requirement change (approved by Renée Okafor, Controller):

- EP-7 rev. 2027-04-30 takes effect for expenses dated on or after July 1, 2027.
  - CR-12(a): regional directors' own lines need approval at $750.00 or more.
  - CR-12(b): client entertainment needs approval at any amount.
  - A10: regional directors' lines are approved by the Controller (E-101).
- Each policy revision applies from its effective date (decided April 28). Lines dated before
  July 1 are decided by EP-7 rev. 2027-03-22, unchanged.

Refactoring (no change in behavior; v1.0's 24 tests pass with two setup lines changed):

- `ExpensePolicy.requires_approval` receives the line and the employee as well as the total.
- The approver is chosen by `ExpensePolicy.approver_for` instead of in `open_request`.
- Policy revisions are kept as a folder of files; `EXPENSE_POLICY` now names that folder.

Fixed:

- A line needing approval from someone with no approver on record is refused with a message.
  In v1.0 it raised an unhandled `ValueError`, which stopped the command line with a traceback.

Deployment: point `EXPENSE_POLICY` at the `policies` folder.
