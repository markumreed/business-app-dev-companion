"""One request and its response, as they crossed HTTP (Appendix E; fictional).

The request is shown as the server received it; the response as the client received
it. The key and the response's Date and Server headers are left out.
"""

import json
from urllib.request import Request, urlopen

from practice_api import KEY, Drafts, running

LINE = {
    "employee_id": "E-121",
    "category": "meals",
    "amount": "38.50",
    "currency": "USD",
}

drafts = Drafts()
with running(drafts) as url:
    request = Request(
        f"{url}/v1/drafts",
        data=json.dumps(LINE).encode("utf-8"),
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {KEY}",
        },
        method="POST",
    )
    with urlopen(request, timeout=5.0) as response:
        status, reason = response.status, response.reason
        received = {
            name: response.headers[name] for name in ("Content-Type", "Content-Length")
        }
        text = response.read().decode("utf-8")

request_line, headers, raw = drafts.received[0]
print("Request, as the server received it:")
print(f"  {request_line}")
for name in ("Accept", "Content-Type", "Content-Length"):
    print(f"  {name}: {headers[name]}")
print("  Authorization: Bearer ****")
print(f"  {raw.decode('utf-8')}")
print("Response, as the client received it:")
print(f"  {status} {reason}")
for name, value in received.items():
    print(f"  {name}: {value}")
for line in text.splitlines():
    print(f"  {line}")
