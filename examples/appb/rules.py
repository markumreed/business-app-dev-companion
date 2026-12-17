"""Inheritance, polymorphism, and composition (Appendix B; fictional case).

Each rule is a class with the same two methods. A claim is composed of its lines and
the rules that check them; it asks each rule without knowing which kind it is.
"""

from decimal import Decimal

from line import ExpenseLine


class Rule:
    """What every rule can do. Subclasses say when they apply."""

    label = "a rule"

    def applies(self, line: ExpenseLine) -> bool:
        raise NotImplementedError

    def finding(self, line: ExpenseLine) -> str:
        return f"{line.line_id} {line.total_paid}: {self.label}"


class ApprovalRule(Rule):
    label = "needs approval (EP-7.2)"

    def __init__(self, limit: Decimal) -> None:
        self.limit = limit

    def applies(self, line: ExpenseLine) -> bool:
        return line.total_paid >= self.limit  # A1: $500.00 or more


class ReceiptRule(Rule):
    label = "needs a receipt (EP-7.3)"

    def __init__(self, limit: Decimal) -> None:
        self.limit = limit

    def applies(self, line: ExpenseLine) -> bool:
        return line.total_paid > self.limit  # A4: over $75.00, not at it


class Claim:
    """A week of lines. It owns its list of lines; the rules are given to it."""

    def __init__(self, employee_id: str, rules: list[Rule]) -> None:
        self.employee_id = employee_id
        self.rules = rules
        self.lines: list[ExpenseLine] = []

    def add(self, line: ExpenseLine) -> None:
        self.lines.append(line)

    def total(self) -> Decimal:
        return sum((line.total_paid for line in self.lines), Decimal("0.00"))

    def findings(self) -> list[str]:
        return [
            rule.finding(line)
            for line in self.lines
            for rule in self.rules
            if rule.applies(line)
        ]


if __name__ == "__main__":
    rules = [ApprovalRule(Decimal("500.00")), ReceiptRule(Decimal("75.00"))]
    claim = Claim("E-114", rules)
    claim.add(ExpenseLine("X-0101", "lodging", Decimal("189.00")))
    claim.add(ExpenseLine("X-0102", "meals", Decimal("48.00"), tip=Decimal("10.00")))
    claim.add(ExpenseLine("X-0103", "supplies", Decimal("500.00")))
    claim.add(ExpenseLine("X-0105", "ground_transport", Decimal("75.00")))
    print(claim.total())
    for finding in claim.findings():
        print(finding)
    print(isinstance(rules[0], Rule), [type(rule).__name__ for rule in rules])
