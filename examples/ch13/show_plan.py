"""Print the v1.2 test plan: what each case expects, then where each expected
outcome comes from (its oracle) and the cases that rely on it."""

from plan import PLAN

NAMES = {"E-117": "Mei", "E-102": "Lucia", "E-108": "Hollis"}

print(f"{'ID':<5}{'Technique':<10}{'Input':<24}Expected")
for case in PLAN:
    # + tax, tip
    money = f"{case.currency} {case.amount}" + ("+" if case.tax != "0.00" else "")
    what = f"{NAMES[case.who]} {money} {case.day:%b} {case.day.day}"
    expected = case.expected.replace(" USD", "")
    # the full reason is in plan.py; the test checks all of it
    if expected.startswith("refused"):
        expected = "refused (" + (
            "no approver)" if "approver" in expected else "no revision)"
        )
    print(f"{case.case_id:<5}{case.technique:<10}{what:<24}{expected}")

print(f"\n{'Oracle':<31}Cases")
cases_by_oracle: dict[str, list[str]] = {}
for case in PLAN:
    cases_by_oracle.setdefault(case.oracle, []).append(case.case_id)
for oracle, ids in cases_by_oracle.items():
    print(f"{oracle:<31}{' '.join(ids)}")
