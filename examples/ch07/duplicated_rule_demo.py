"""One $500.00 line, three copies of the approval rule, two answers."""

from decimal import Decimal

from before_approval_step import route_to_manager
from before_audit import audit_flags
from before_preview import preview_needs_approval

line = Decimal("500.00")
print("Preview tells the employee approval is needed:", preview_needs_approval(line))
print("Approval step sends it to the manager:       ", route_to_manager(line))
print("Audit report expects an approval:            ", audit_flags(line))
