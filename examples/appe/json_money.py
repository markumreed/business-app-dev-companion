"""JSON values as Python reads them, and why money travels as a string
(Appendix E; fictional).
"""

import json
from decimal import Decimal

TEXT = (
    '{"id": "D-001", "lines": 2, "rate": 0.7146,'
    ' "paid": true, "note": null, "tags": []}'
)
for name, value in json.loads(TEXT).items():
    print(f"{name:<6}{type(value).__name__:<9}{value!r}")

print("0.10 as a JSON number, times 3:   ", json.loads("0.10") * 3)
print(
    "The same, with parse_float=Decimal:", json.loads("0.10", parse_float=Decimal) * 3
)
print("0.10 as a JSON string, times 3:   ", Decimal(json.loads('"0.10"')) * 3)
try:
    json.dumps({"amount": Decimal("38.50")})
except TypeError as error:
    print("TypeError:", error)
print("Sent as a string instead:", json.dumps({"amount": str(Decimal("38.50"))}))
