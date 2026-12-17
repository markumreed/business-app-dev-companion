"""Draft requirements for the expense application (fictional case), each
traced to its source.

Sources: EP-7 clauses, interview notes (I-1 Renée, I-2 Marcus, I-3 Aisha, I-4 Jun), and
the audit finding (AUD). FR = functional requirement, NFR = nonfunctional requirement.
"""

SOURCES = {"EP-7.2", "EP-7.3", "EP-7.6", "I-1", "I-2", "I-3", "I-4", "AUD"}

REQUIREMENTS = [
    {
        "id": "FR-1",
        "type": "FR",
        "source": "EP-7.2, I-1",
        "text": (
            "Flag every expense line of $500.00 or more as requiring manager approval."
        ),
    },
    {
        "id": "FR-2",
        "type": "FR",
        "source": "AUD, I-1",
        "text": (
            "Record who approved each flagged line, when, and under "
            "which policy version."
        ),
    },
    {
        "id": "FR-3",
        "type": "FR",
        "source": "I-4",
        "text": "Show a submitter, before submission, which lines will need approval.",
    },
    {
        "id": "NFR-1",
        "type": "NFR",
        "source": "I-3",
        "text": (
            "An approver can decide one flagged line in under two minutes on a phone."
        ),
    },
    {
        "id": "NFR-2",
        "type": "NFR",
        "source": "I-2",
        "text": "Amounts are stored and compared to the cent, with no rounding error.",
    },
    # Drafted by an AI assistant from the interview notes (see the chapter):
    {
        "id": "FR-6",
        "type": "FR",
        "source": "",
        "text": (
            "Automatically reject claims submitted more than 60 days "
            "after the expense date."
        ),
    },
    {
        "id": "FR-7",
        "type": "FR",
        "source": "I-5",
        "text": (
            "Escalate approvals not decided within 48 hours to the regional director."
        ),
    },
]
