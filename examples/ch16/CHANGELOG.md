# Changelog: Kestrel Ridge expense application (fictional)

## v1.5 (June 11, 2027): explanations for approvers

Added (Aisha Rahman's request of June 7; Sam Whitfield's acceptance criteria of June 8):

- **Explanations (`explain.py`).** `facts` builds the decision record an explanation may use;
  `explain` asks a language model for one or two sentences and sends them only if every check
  passes. Otherwise the approver gets `template`, the same facts in fixed words. Nothing here can
  change a decision, and generated text is never part of the approval record.
- **Checks (`claims.py`).** Amounts, line IDs, policy revisions, and names must be in the record or
  the policy text; a strict comparison ("exceeds") is refused when the total equals the limit;
  words that say no approval is needed are refused; omissions of the total, the limit (or the
  any-amount category), and a converted line's currency are reported.
- **Model client (`model_client.py`).** Chat Completions requests with a JSON schema, a timeout, and
  every failure turned into `ModelUnavailable`. MODEL_URL, MODEL_NAME, MODEL_API_KEY, and
  MODEL_TIMEOUT_SECONDS come from the environment; with no MODEL_URL, no model is called. The key is
  sent only as a header and never printed.
- **Policy text (`policy_text.py`, `policy_text/`).** The words of each EP-7 revision, looked up by
  the revision and rule that decided the line. The June 8 draft's word search is removed: it found
  the 2023 rule.
- **Evidence.** `captured/runs.json` holds 240 real replies (December 15, 2026; two open-weight
  models served locally); `runs_summary.py`, `cost_latency.py`, and `explain_demo.py` read it.
  `fake_model.py` serves constructed replies for the tests in `test_explain.py`.

Not done: converted lines get the template until a revised prompt passes a new trial (every
captured reply left out the currency). Ambiguous wording is sampled by hand during the pilot.

## v1.4 (June 4, 2027): check before you submit

Added (usability rounds of May 24-25 and June 1; records in `sessions.csv`):

- **A preview before submission (FR-3).** `preview_expense` makes the same decision as
  `submit_expense` and stores nothing. Both call `decide`, so a preview and a submission cannot
  disagree; `test_preview.py` checks every case in the test plan both ways. The preview gives the
  total in U.S. dollars, whether approval is needed and from whom, whether a receipt is needed, the
  reasons, and what the application does not check (7.4 to 7.6).
- **Phone pages (`web_pages.py`).** "Check this line", then "Submit"; the page asks for the total
  paid and then "of which tip" and "of which tax" (finding 1-I1); categories in everyday words
  (1-I2); labels above fields, 44-pixel fields, a viewport tag (1-I4); an error keeps everything
  typed and names its field (1-I5). Submission decides again from the values; it never trusts a
  decision carried in the page.

Unchanged: the domain, EP-7's rules, the card import, and `web_form.handle_submission` (still
available to anything that posts the v1.3 fields).

Not done: Workflow B (card lines held as drafts for the employee to confirm) waits for the pilot's
count of card and typed lines (1-R6). Pre-clearance before spending went to Renée Okafor (A9).

## v1.3 (May 19, 2027): D-1 and D-2 repaired

Fixed (defect reports D-1 and D-2; the original failing tests are in `test_defects.py`):

- **D-1 (severity S1, more permissive than EP-7).** The card import compared a line's total with the
  $500.00 limit before converting it to U.S. dollars, so a EUR 480.00 hotel ($514.32) needed no
  approval. On May 12-14 two lines skipped approval, and a C$612.40 line ($434.87) was sent for
  approval it did not need. The import now submits every line through
  `submit_expense`, which converts first (rule 7.7) and then applies 7.2 and 7.3.
- **D-2 (severity S2, stricter than EP-7; recorded totals wrong).** The card import read feed v2's
  `charged` as the amount before the tip and then added `gratuity` again. The provider's specification
  says `charged` includes the gratuity. The amount is now `charged` minus `gratuity`. Thirteen lines
  were overstated on May 12-14 ($199.59 in all); two of them were sent for approval they did not need.
- The import still asks the bank once per currency and date in a run (`OncePerRun`).

Cause (root cause analysis, May 17): the batch import in v1.2.1 decided EP-7 itself instead of
calling the service layer, against the architecture decision of April 21 (Chapter 11). Its pull
request combined a required format change with a refactoring, against the team's April rule.

Tests:

- New: `test_defects.py` (32 tests): the two original failing tests; every plan case sent through the
  card import; every May 12 line recorded at what was charged; and a static check that no interface
  calls a rule itself (`find_rule_calls.py`).
- Plan cases X-04 to X-06: lines in a currency other than U.S. dollars on each side of the limit.
- 125 tests in all.

## v1.2.1 (May 11, 2027): card feed v2 and batch import (withdrawn May 14)

- Reads the card provider's feed version 2 (`charged`, `gratuity`), delivered from May 12.
- Decides every line first, then saves, asking the bank once per currency and date.
- The 90 tests passed. The import was paused on May 14 after D-1 was reported; the feeds delivered
  May 15 to 19 were held and imported by v1.3.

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
