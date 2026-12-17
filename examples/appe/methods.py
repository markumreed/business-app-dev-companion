"""Safe and idempotent methods, shown by sending each request twice
(Appendix E; fictional).
"""

from client import call
from practice_api import Drafts, running

LINE = {
    "employee_id": "E-121",
    "category": "meals",
    "amount": "38.50",
    "currency": "USD",
}
FIXED = {**LINE, "amount": "35.80"}

drafts = Drafts()
with running(drafts) as url:

    def send(method: str, path: str, body: object = None) -> None:
        status, answer = call(url, method, path, body)
        if "id" in answer:
            shown = f"{answer['id']} amount {answer['amount']}"
        else:
            shown = answer.get("drafts", answer)
        print(f"  {method:<5} {path:<17} -> {status}  {shown}")

    print("POST twice: each request makes a new draft (not idempotent)")
    send("POST", "/v1/drafts", LINE)
    send("POST", "/v1/drafts", LINE)
    print("GET twice: nothing changes (safe)")
    send("GET", "/v1/drafts")
    send("GET", "/v1/drafts")
    print("PUT twice: the second leaves the draft as the first did (idempotent)")
    send("PUT", "/v1/drafts/D-001", FIXED)
    send("PUT", "/v1/drafts/D-001", FIXED)
    print("PATCH: changes one field and keeps the rest")
    send("PATCH", "/v1/drafts/D-002", {"receipt_attached": True})

for line_id, line in drafts.lines.items():
    print(f"{line_id}: {line['amount']} receipt: {line.get('receipt_attached', '-')}")
