"""Functions, parameters, return values, methods, and scope (Appendix A)."""

from decimal import Decimal

APPROVAL_LIMIT = Decimal("500.00")  # module level: every function here can read it


def needs_approval(amount: Decimal, limit: Decimal = APPROVAL_LIMIT) -> bool:
    return amount >= limit  # A1: $500.00 or more


def note(line_id: str, text: str) -> None:
    print(f"{line_id}: {text}")


print(needs_approval(Decimal("512.40")))
print(needs_approval(Decimal("512.40"), limit=Decimal("1000.00")))
result = note("X-0104", "approval requested")
print(result)

names = ["meals", "lodging"]
print(names.append("airfare"), names)
print("  Lodging ".strip().lower(), "X-0104".startswith("X-"))


def flag(line_id: str, flagged: list[str] = []) -> list[str]:  # noqa: B006 (on purpose)
    flagged.append(line_id)
    return flagged


first = flag("X-0101")
print(first)
second = flag("X-0102")
print(second, first is second)

count = 0


def add_one() -> None:
    count = count + 1  # noqa: F823, F841 (on purpose)


try:
    add_one()
except UnboundLocalError as error:
    print(type(error).__name__)
    print(error)
