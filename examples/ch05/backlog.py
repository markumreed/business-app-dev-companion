"""A draft backlog for the expense application's first version
(fictional case), with MoSCoW.

Each story traces to a requirement in requirements_list.py, or to the problem statement
(PS) or the scope statement (SCOPE). Estimates are in team days. The priorities are the
team's draft, for Sam Whitfield to confirm with Renée Okafor and Aisha Rahman.
"""

from decimal import Decimal

PLANNED = ("Must", "Should", "Could")
# MoSCoW guidance: typically no more than 60% Must Have effort
MUST_LIMIT = Decimal("0.60")

STORIES = [
    {
        "id": "US-1",
        "source": "FR-1",
        "priority": "Must",
        "days": 3,
        "story": (
            "As an approving manager, I want every line of $500.00 or more flagged for "
            "my approval, so that no line that needs me is paid without me."
        ),
    },
    {
        "id": "US-2",
        "source": "FR-2",
        "priority": "Must",
        "days": 5,
        "story": (
            "As an internal auditor, I want a record of who approved each flagged "
            "line, when, and under which policy version, so that I can show the "
            "policy was followed."
        ),
    },
    {
        "id": "US-3",
        "source": "FR-3",
        "priority": "Should",
        "days": 3,
        "story": (
            "As a field sales representative, I want to see which lines "
            "will need approval before I submit, so that my reports are not "
            "sent back weeks later."
        ),
    },
    {
        "id": "US-4",
        "source": "PS",
        "priority": "Should",
        "days": 3,
        "story": (
            "As an Accounts Payable clerk, I want approved lines in a file the "
            "accounting system can import, so that I stop re-keying them."
        ),
    },
    {
        "id": "US-5",
        "source": "NFR-1",
        "priority": "Could",
        "days": 4,
        "story": (
            "As an approving manager, I want to decide a flagged line on my phone in "
            "under two minutes, so that approvals do not wait until I am at a desk."
        ),
    },
    {
        "id": "US-6",
        "source": "SCOPE",
        "priority": "Won't",
        "days": None,
        "story": (
            "As an employee, I want my mileage calculated from my trips, so that I do "
            "not have to work it out."
        ),
    },
]


def effort_shares(stories: list[dict]) -> dict[str, Decimal]:
    """Each priority's share of planned effort; Won't Have stories are not planned."""
    planned = [s for s in stories if s["priority"] in PLANNED]
    total = sum(s["days"] for s in planned)
    if total == 0:
        return {p: Decimal("0") for p in PLANNED}
    return {
        p: Decimal(sum(s["days"] for s in planned if s["priority"] == p))
        / Decimal(total)
        for p in PLANNED
    }


def must_share_ok(stories: list[dict], limit: Decimal = MUST_LIMIT) -> bool:
    """True if Must Have stories take no more than `limit` of the planned effort."""
    return effort_shares(stories)["Must"] <= limit


if __name__ == "__main__":
    shares = effort_shares(STORIES)
    print(f"{'Priority':<9}{'Days':>5}  Share of planned effort")
    for p in PLANNED:
        days = sum(s["days"] for s in STORIES if s["priority"] == p)
        print(f"{p:<9}{days:>5}  {shares[p]:.0%}")
    later = ", ".join(s["id"] for s in STORIES if s["priority"] == "Won't")
    print(f"Won't Have this time: {later}")
    print(
        f"Must Have effort within {MUST_LIMIT:.0%}: "
        f"{'yes' if must_share_ok(STORIES) else 'NO'}"
    )
