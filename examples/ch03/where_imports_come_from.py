"""Where each import would come from (Chapter 3): the standard library, this project,
or an installed package. The script asks Python where it would look; it imports none."""

import sys
from importlib.metadata import packages_distributions, version
from importlib.util import find_spec
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
NAMES = [
    "decimal",
    "csv",
    "expense_rules",
    "pandas",
    "numpy",
    "dateutil",
    "expense_report",
]


def source_of(name: str) -> str:
    if name in sys.stdlib_module_names:
        return "standard library"
    spec = find_spec(name)
    if spec is None:
        return "not found: import would raise ModuleNotFoundError"
    if Path(spec.origin).resolve().parent == PROJECT:
        return f"this project ({Path(spec.origin).name})"
    installed_as = packages_distributions()[name][0]  # the name pip installed it under
    return f"installed package {installed_as} {version(installed_as)}"


if __name__ == "__main__":
    for name in NAMES:
        print(f"{name:<16}{source_of(name)}")
