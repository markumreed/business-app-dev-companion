"""The same typed text through both parsers (Chapter 3); a list stands in for typing."""

from expense_rules import requires_approval
from parse_amount import ask_for_amount, parse_amount_silently

typed = "$512.40"
amount = parse_amount_silently(typed)
print(
    f"Silent version: {typed!r} becomes {amount}; approval required: "
    f"{requires_approval(amount)}"
)

print("Careful version, asking up to three times:")
amount = ask_for_amount(iter(["$512.40", "512,40", "512.40"]))
print(f"  Recorded: {amount}; approval required: {requires_approval(amount)}")
