"""Encapsulation: an approval request that can be decided once (Appendix B; fictional
people). The status is read through a property and changed only by the methods that
enforce the rule."""

from datetime import datetime


class ApprovalRequest:
    def __init__(self, request_id: str, approver_id: str) -> None:
        self.request_id = request_id
        self.approver_id = approver_id
        self._status = "pending"  # the underscore: not for use outside the class
        self._decided_at: datetime | None = None

    @property
    def status(self) -> str:
        return self._status

    def approve(self, by: str, at: datetime) -> None:
        self._decide("approved", by, at)

    def reject(self, by: str, at: datetime) -> None:
        self._decide("rejected", by, at)

    def _decide(self, outcome: str, by: str, at: datetime) -> None:
        if by != self.approver_id:
            raise PermissionError(f"{by} is not the approver for {self.request_id}")
        if self._status != "pending":
            raise ValueError(f"{self.request_id} is already {self._status}")
        self._status, self._decided_at = outcome, at


if __name__ == "__main__":
    request = ApprovalRequest("AR-0042", approver_id="E-103")
    request.approve(by="E-103", at=datetime(2027, 3, 4, 9, 15))
    print(request.status)
    attempts = [
        lambda: request.reject(by="E-103", at=datetime(2027, 3, 4, 9, 20)),
        lambda: setattr(request, "status", "pending"),
        lambda: ApprovalRequest("AR-0043", "E-103").approve("E-114", datetime.now()),
    ]
    for attempt in attempts:
        try:
            attempt()
        except (ValueError, AttributeError, PermissionError) as error:
            print(f"{type(error).__name__}: {error}")
    request._status = "pending"  # possible, and a defect: Python only marks the name
    print(request.status)
