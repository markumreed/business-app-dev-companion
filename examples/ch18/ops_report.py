"""The four golden signals, as far as the request log shows them (fictional case).

    docker logs expenses 2>&1 | python ops_report.py

Traffic, errors, and latency come from the one line web_app.py logs per request.
Saturation (memory, processor, disk) comes from the server, not from this log.
"""

import re
import statistics
import sys
from collections import Counter

LINE = re.compile(r"expense_app\.requests (GET|POST) (\S+) (\d{3}) (\d+) ms$")


def summary(lines: list[str]) -> list[str]:
    found = [m.groups() for line in lines if (m := LINE.search(line.rstrip()))]
    if not found:
        return ["no requests in the log"]
    times = sorted(int(ms) for *_, ms in found)
    errors = Counter(
        f"{status} {path}" for _, path, status, _ in found if status >= "500"
    )
    p95 = (
        statistics.quantiles(times, n=20, method="inclusive")[-1]
        if len(times) > 1
        else times[0]
    )
    report = [
        f"traffic:  {len(found)} requests",
        f"errors:   {sum(errors.values())} answered 5xx"
        + "".join(f"; {n} x {what}" for what, n in sorted(errors.items())),
        f"latency:  median {statistics.median(times):.0f} ms, 95th percentile "
        f"{p95:.0f} ms, slowest {times[-1]} ms",
    ]
    return report


if __name__ == "__main__":
    print(*summary(sys.stdin.readlines()), sep="\n")
