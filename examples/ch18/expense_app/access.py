"""Authorization (v1.6): what each signed-in person may do (fictional case).

Each role is granted a set of permissions; anything not granted is refused, including
every permission for a role this table doesn't know (deny by default). Most permissions
also depend on a relationship: whose line it is, whose manager the reader is, and who
the request's approver is. The person comes from the session, never from the form.
"""

from .domain import ApprovalRequest, Employee

EVERYONE = frozenset({"submit own", "read own"})
GRANTS = {
    "employee": EVERYONE,
    "manager": EVERYONE | {"read reports", "decide assigned"},
    "regional_director": EVERYONE | {"read reports", "decide assigned"},
    "ap_specialist": EVERYONE | {"read all"},  # to pay lines; changes none
    "auditor": EVERYONE | {"read all"},  # to audit lines; changes none
}


class Forbidden(PermissionError):
    """The signed-in person may not do this."""


def granted(user: Employee) -> frozenset[str]:
    return GRANTS.get(user.role, frozenset())


def may_submit_for(user: Employee, employee_id: str) -> bool:
    return "submit own" in granted(user) and employee_id == user.employee_id


def may_read(user: Employee, owner: Employee, approver_id: str | None) -> bool:
    """A line belongs to `owner`; `approver_id` decides it (None if no approval)."""
    can = granted(user)
    return (
        "read all" in can
        or ("read own" in can and owner.employee_id == user.employee_id)
        or ("read reports" in can and owner.manager_id == user.employee_id)
        or ("decide assigned" in can and approver_id == user.employee_id)
    )


def may_decide(user: Employee, request: ApprovalRequest) -> bool:
    assigned = request.approver_id == user.employee_id
    return "decide assigned" in granted(user) and assigned
