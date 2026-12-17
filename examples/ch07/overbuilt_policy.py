"""An assistant's design for "make the policy easy to change" (a
constructed teaching example).

Not part of v0.4. Chapter 7 evaluates it. Every class works; the question is whether the
business needs any of them.
"""

from abc import ABC, abstractmethod
from decimal import Decimal

from expense_model import Expense


class ApprovalRule(ABC):
    @abstractmethod
    def applies(self, expense: Expense) -> bool: ...


class InclusiveApprovalRule(ApprovalRule):
    def __init__(self, limit: Decimal) -> None:
        self.limit = limit

    def applies(self, expense: Expense) -> bool:
        return expense.total_paid >= self.limit


class ExclusiveApprovalRule(ApprovalRule):
    def __init__(self, limit: Decimal) -> None:
        self.limit = limit

    def applies(self, expense: Expense) -> bool:
        return expense.total_paid > self.limit


class ApprovalRuleFactory:
    _registry: dict[str, type[ApprovalRule]] = {
        "inclusive": InclusiveApprovalRule,
        "exclusive": ExclusiveApprovalRule,
    }

    @classmethod
    def create(cls, kind: str, limit: Decimal) -> ApprovalRule:
        return cls._registry[kind](limit)


class PolicyContext:
    def __init__(self, rule: ApprovalRule) -> None:
        self.rule = rule

    def requires_approval(self, expense: Expense) -> bool:
        return self.rule.applies(expense)
