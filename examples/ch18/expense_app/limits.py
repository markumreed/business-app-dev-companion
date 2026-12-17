"""v1.7: a limit on failed sign-ins for each employee ID (fictional case).

After five failures within 15 minutes, more attempts for that ID are refused without
checking the password, until the oldest failure is 15 minutes old. Someone who knows an
ID can therefore keep that person out for a while: the trade-off OWASP warns about,
accepted for the pilot and logged so it can be seen. The failures are kept in memory,
so they are lost when the server restarts, and each server process keeps its own.

A password check takes about 0.2 seconds, and the server answers eight requests at
once. If attempts were counted only when they failed, eight guesses sent together
could all be checked before the first failure was counted. So `begin` counts a check
in progress against the limit, in the same step that tests the limit, and every
attempt that begins ends in exactly one of `failed`, `succeeded`, or `abandoned`.
"""

import threading
from collections import Counter, deque
from datetime import datetime, timedelta

ATTEMPTS, WINDOW = 5, timedelta(minutes=15)


class SignInLimiter:
    def __init__(self, attempts: int = ATTEMPTS, window: timedelta = WINDOW) -> None:
        self.attempts, self.window = attempts, window
        self.failures: dict[str, deque[datetime]] = {}
        self.checking: Counter[str] = Counter()  # passwords being checked now
        self.lock = threading.Lock()  # the server answers requests on several threads

    def begin(self, employee_id: str, now: datetime) -> bool:
        """Refuse the attempt, or count it as in progress: one step, under the lock."""
        with self.lock:
            recent = self.failures.get(employee_id, deque())
            while recent and recent[0] <= now - self.window:
                recent.popleft()
            if not recent:
                self.failures.pop(employee_id, None)
            if len(recent) + self.checking[employee_id] >= self.attempts:
                return False
            self.checking[employee_id] += 1
            return True

    def failed(self, employee_id: str, now: datetime) -> None:
        """A wrong password: the check in progress becomes a failure."""
        with self.lock:
            self._end(employee_id)
            self.failures.setdefault(employee_id, deque()).append(now)

    def succeeded(self, employee_id: str) -> None:
        """A right password: the check ends, and earlier failures are forgotten."""
        with self.lock:
            self._end(employee_id)
            self.failures.pop(employee_id, None)

    def abandoned(self, employee_id: str) -> None:
        """The check never finished (an error): neither a failure nor a success."""
        with self.lock:
            self._end(employee_id)

    def _end(self, employee_id: str) -> None:
        self.checking[employee_id] -= 1
        if self.checking[employee_id] <= 0:
            del self.checking[employee_id]
