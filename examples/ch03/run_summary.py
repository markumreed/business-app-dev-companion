"""Run weekly_summary on Jun's week and print the result."""

from expense_rules import weekly_summary
from sample_week import JUN_WEEK

summary = weekly_summary(JUN_WEEK)
print("Total:          ", summary["total"])
print("Needs approval: ", summary["needs_approval"])
print("Needs receipt:  ", summary["needs_receipt"])
