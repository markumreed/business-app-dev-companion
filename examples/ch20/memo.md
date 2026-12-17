# Pilot recommendation: the expense application, v1.7.1

**To:** the leadership team, Kestrel Ridge Outfitters (fictional)
**From:** Sam Whitfield, IT business partner, and the reader
**Date:** July 28, 2027

**Recommended decision.** Approve a limited pilot with field sales, on the conditions
below. Do not roll the application out to the company until the pilot meets its targets
and the export to the accounting system is built and tested.

**Business problem.** An internal audit found 14 of 120 sampled reports with lines over
$500 and no recorded approval [E1]. Reimbursement takes a median of 17 days, and
Accounts Payable spends about two days a week typing lines and chasing approvals [E2].

**Proposed application.** Employees check each line against policy EP-7 before they
submit it. Lines that need approval go to the approver, and every decision is recorded
with the policy revision that applied.

**Evidence supporting the recommendation.**

- Version 1.7.1 passes all 263 of its automated tests [E3]. They check the rules as
  written down; they can't show that no defects remain.
- Eight employees used it in two rounds of observation, and the problems the first
  round found were fixed and checked in the second [E4].
- Sign-in, access rules, and data handling were reviewed, and a backup was restored on
  purpose [E5] [E6].
- Over three years, keeping the application with the export is worth $17,860 at the
  most likely estimates, but the median of 20,000 simulated outcomes is $4,000, and 43%
  of them lose money [E7] [E8].
- Without the export, or by buying the product we evaluated, the company loses money in
  99% and 100% of outcomes [E9].

**Known limitations.** Accounts Payable will keep typing approved lines into the
accounting system until the export is built. Pilot users sign in with passwords set for
the pilot, not the company sign-in, so the record shows which account acted, not who
was holding it [E15].

**Unresolved risks.** Field sales may keep using the spreadsheet; the export may be
late; only two people know the code; no one decides for an approver who is away; and
the policy is silent on late claims [E15].

**Pilot participants.** 35 people in field sales and their approvers [E13].

**Scope.** Their expense lines only. Lines already in the spreadsheet are paid as they
are today. The spreadsheet process stays in place as the way back, and lines already in
the application are paid from the application. The pilot costs $4,779 of staff time and
no cash [E11].

**Duration.** Monday, August 2 to Friday, September 24, 2027, with a review on August 27
[E13].

**Success measures.** An approval recorded for 100% of lines that need one; a median of
9 days or fewer to payment; 90% of the group's lines in the application by week 6; and
no more than 6 hours of maintenance a week [E14].

**Monitoring responsibilities.** Elena Vargas checks every payment weekly. Marcus
Lindqvist reports days to payment and Accounts Payable's minutes. Aisha Rahman times
approvals and samples explanations. Sam Whitfield reports take-up, Kofi Asante logs
maintenance, and Hollis Grant watches the service.

**Conditions for stopping the pilot.** Any line that needed approval paid without one,
or any exposure of employee data, stops it. An outage not restored within one working
hour pauses it [E6].

**Conditions that would change the recommendation.** Approvers' minutes, maintenance
hours, and take-up decide the value, about $50,000 each [E10]. We will recommend the
rollout only if every target is met and the simulation, re-run with the pilot's
measurements, gives less than a 25% chance of a loss [E16].

**Exact application version.** Version 1.7.1, released July 9, 2027, as tested in
staging [E3].
