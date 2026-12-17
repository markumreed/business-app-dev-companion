"""Find money limits written outside ExpensePolicy: each is a second copy of a rule."""

import ast
from pathlib import Path

LIMITS = {"500", "500.00", "75", "75.00", "60", "60.00"}


def duplicated_limits(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    policy_lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "ExpensePolicy":
            policy_lines.update(range(node.lineno, node.end_lineno + 1))
    found = []
    for node in ast.walk(tree):
        is_limit = isinstance(node, ast.Constant) and str(node.value) in LIMITS
        if is_limit and node.lineno not in policy_lines:
            found.append(
                f"{path.name}:{node.lineno} limit {node.value!r} outside ExpensePolicy"
            )
    return found


if __name__ == "__main__":
    for name in ("expense_model.py", "ui_after_ai_refactor.py"):
        problems = duplicated_limits(Path(name))
        print(f"{name}: {'one owner per rule' if not problems else 'DUPLICATED RULE'}")
        for problem in problems:
            print("  ", problem)
