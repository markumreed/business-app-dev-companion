"""The Strategy pattern (Chapter 7): interchangeable ways to tell an
approver a line is waiting.

Not part of v0.4. Any object with a send(request) method that returns what was
sent can be a Notifier; the Protocol states that contract without requiring a
shared parent class.
"""

from typing import Protocol

from expense_model import ApprovalRequest


class Notifier(Protocol):
    def send(self, request: ApprovalRequest) -> str: ...


class EmailNotifier:
    def send(self, request: ApprovalRequest) -> str:
        return (
            f"email to {request.approver_id}: Expense line "
            f"{request.expense_id} is waiting for "
            f"your decision (request {request.request_id})."
        )


class TextMessageNotifier:
    def send(self, request: ApprovalRequest) -> str:
        return (
            f"text to {request.approver_id}: {request.expense_id} needs your decision"
        )


def tell_approver(request: ApprovalRequest, notifier: Notifier) -> str:
    """Tell the approver that a request is waiting. The caller chooses how."""
    return notifier.send(request)


if __name__ == "__main__":
    request = ApprovalRequest("R-0002", "X-0703", "E-103", "EP-7 rev. 2027-03-22")
    for notifier in (EmailNotifier(), TextMessageNotifier()):
        print(tell_approver(request, notifier))
