"""Static analysis: find presentation code that applies EP-7's rules itself.

Chapter 11's architecture decision: every interface submits through the service layer,
so every interface applies the same rules in the same order. This reads the source
without running it and reports any call to a rule outside the domain and service layers.
"""

import ast
from pathlib import Path

PRESENTATION = ["cli.py", "web_pages.py", "nightly_import.py"]  # v1.6: no web_form
RULES = {"requires_approval", "approval_limit_for", "approver_for", "requires_receipt",
         "open_request", "convert", "usd_total"}  # fmt: skip


def rule_calls(module: Path) -> list[tuple[int, str]]:
    """(line, rule) for every call to a rule in one module."""
    found = []
    for node in ast.walk(ast.parse(module.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call):
            name = getattr(node.func, "attr", getattr(node.func, "id", None))
            if name in RULES:
                found.append((node.lineno, name))
    return sorted(found)


def report(app: Path) -> list[str]:
    return [
        f"{name}:{line}  calls {rule}"
        for name in PRESENTATION
        for line, rule in rule_calls(app / name)
    ]


if __name__ == "__main__":
    found = report(Path(__file__).parent / "expense_app")
    print(f"v1.6: {len(found)} rule calls in the presentation layer")
    for line in found:
        print(f"  {line}")
