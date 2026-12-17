"""Small, deliberate defects ("mutants") in the rules, each breaking one decision."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Mutant:
    mutant_id: str
    file: str  # under expense_app/
    change: str
    breaks: str
    edits: tuple[tuple[str, str], ...]  # (text in the file, its replacement)


MUTANTS = [
    Mutant("M1", "policy.py", "approval: >= becomes >", "A1",
           (("total_usd >= self.approval", "total_usd > self.approval"),)),
    Mutant("M2", "policy.py", "receipt: > becomes >=", "A4",
           (("total_usd > self.receipt", "total_usd >= self.receipt"),)),
    Mutant("M3", "policy.py", "client entertainment rule removed", "CR-12(b)",
           (("if expense.category in self.approval_at_any_amount:", "if False:"),)),
    Mutant("M4", "policy.py", "a revision starts the day after", "Effective date",
           (("p.effective <= day", "p.effective < day"),)),
    Mutant("M5", "policy.py", "director limit for everyone", "CR-12(a)",
           (('employee.role == "regional_director"\n'
             "            and self.director_approval_limit",
             "self.director_approval_limit"),)),
    Mutant("M6", "policy.py", "Controller approves anyone with no manager", "A10",
           (('employee.role == "regional_director" and self.director_approver',
             "self.director_approver"),)),
    Mutant("M7", "domain.py", "conversion rounds half to even", "Rounding",
           (("rounding=ROUND_HALF_UP", "rounding=ROUND_HALF_EVEN"),
            ("import ROUND_HALF_UP,", "import ROUND_HALF_EVEN, ROUND_HALF_UP,"))),
    Mutant("M8", "domain.py", "tax left out of the total", "A3",
           (("self.amount + self.tax + self.tip", "self.amount + self.tip"),)),
]  # fmt: skip
