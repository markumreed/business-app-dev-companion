"""The status codes the practice API sends, and why (Appendix E; fictional).

The 400 response lists what draft_line.schema.json found wrong, in the words of the
jsonschema package; long messages are wrapped to fit the page.
"""

import textwrap

from client import call
from practice_api import KEY, Drafts, running

GOOD = {
    "employee_id": "E-121",
    "category": "meals",
    "amount": "38.50",
    "currency": "USD",
}
BAD = {"employee_id": "121", "category": "snacks", "amount": 38.5, "tip": "5.00"}

with running(Drafts()) as url:
    cases = [
        ("A valid draft", "POST", "/v1/drafts", GOOD, KEY),
        ("Read it back", "GET", "/v1/drafts/D-001", None, KEY),
        ("An invalid draft", "POST", "/v1/drafts", BAD, KEY),
        ("No API key", "GET", "/v1/drafts/D-001", None, None),
        ("A draft that doesn't exist", "GET", "/v1/drafts/D-404", None, KEY),
    ]
    for label, method, path, body, key in cases:
        status, answer = call(url, method, path, body, key=key)
        print(f"{label}: {method} {path}")
        print(f"  {status}  {answer.get('error') or answer['id']}")
        for problem in answer.get("problems", []):
            print(
                textwrap.fill(
                    problem, 84, initial_indent="    - ", subsequent_indent="      "
                )
            )
