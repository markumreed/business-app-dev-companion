"""A smoke test of a running deployment (fictional case): does each kind of request
work end to end, through the real server, database, and connections?

    SMOKE_PASSWORD=... python smoke.py https://expenses-staging.kestrelridge.example

It signs in as two staging test accounts (Mei Chen, E-117; Aisha Rahman, E-103),
submits a line that needs approval, and approves it. Run it after every deployment.
Staging only: it writes to the database it tests.
"""

import http.client
import os
import re
import sys
from http.cookies import SimpleCookie
from urllib.parse import urlencode, urlsplit


class Site:
    def __init__(self, url: str) -> None:
        self.url, self.cookie = url, ""
        parts = urlsplit(url)
        kind = http.client.HTTPSConnection if parts.scheme == "https" else None
        self.connect = lambda: (kind or http.client.HTTPConnection)(
            parts.netloc, timeout=10
        )

    def send(self, method: str, path: str, form: dict | None = None) -> tuple[int, str]:
        headers = {"Origin": self.url, "Cookie": self.cookie}  # as the site's own form
        body = urlencode(form) if form else None
        if body:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        connection = self.connect()
        connection.request(method, path, body, headers)
        answer = connection.getresponse()
        if session := SimpleCookie(answer.getheader("Set-Cookie", "")).get("session"):
            self.cookie = f"session={session.value}"
        text = answer.read().decode()
        connection.close()
        return answer.status, text


def main(url: str, password: str) -> int:
    site, failures = Site(url.rstrip("/")), 0

    def step(name: str, expected: int, method: str, path: str, form=None) -> str:
        nonlocal failures
        status, text = site.send(method, path, form)
        failures += status != expected
        print(f"{'ok  ' if status == expected else 'FAIL'} {status} {name}")
        return text

    line = {"action": "submit", "date": "2027-07-06", "category": "lodging"}
    step("health", 200, "GET", "/health")
    step("sign in (Mei Chen)", 303, "POST", "/sign-in",
         {"employee_id": "E-117", "password": password})  # fmt: skip
    saved = step(
        "submit a $600.00 hotel", 201, "POST", "/expenses", line | {"total": "600.00"}
    )
    step("check a CAD line (the bank)", 200, "POST", "/expenses", line | {
        "action": "check", "date": "2027-05-28", "total": "640.00", "currency": "CAD"
    })  # fmt: skip
    step("sign in (Aisha Rahman)", 303, "POST", "/sign-in",
         {"employee_id": "E-103", "password": password})  # fmt: skip
    queue = step("her waiting requests", 200, "GET", "/requests")
    found = re.findall(r'href="(/requests/R-\d+)"', queue)
    if "Sent to Aisha Rahman" in saved and found:
        step("approve the newest", 200, "POST", found[-1], {"decision": "approve"})
    else:
        failures += 1
        print("FAIL the hotel never reached Aisha's requests")
    print(f"{failures} of the steps failed" if failures else "every step passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], os.environ["SMOKE_PASSWORD"]))
