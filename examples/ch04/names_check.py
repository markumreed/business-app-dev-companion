"""Check an AI explanation against the code it claims to describe.

Every function an explanation names should exist in the project. A name that does not
exist means the explanation was not based on this code, however confident it sounds.
"""

import ast
from pathlib import Path

PROJECT_FILE = Path("../ch03/expense_rules.py")  # application v0.2

# Function names mentioned in the assistant's explanation (see the chapter).
MENTIONED = [
    "requires_approval",
    "convert_to_usd",
    "get_exchange_rate",
    "weekly_summary",
]


def defined_functions(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}


defined = defined_functions(PROJECT_FILE)
for name in MENTIONED:
    print(f"{name:<20} {'found' if name in defined else 'NOT IN THE CODE'}")
