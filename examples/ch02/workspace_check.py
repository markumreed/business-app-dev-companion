"""Workspace check for the Kestrel Ridge expense project (Chapter 2).

Run it from the project folder with the interpreter you will use for the project:
    python workspace_check.py
Every line should start with OK before you continue to Chapter 3.
"""

import importlib.util
import sys
from collections.abc import Callable, Iterable

MINIMUM_PYTHON = (3, 12)
REQUIRED_PACKAGES = ("pytest",)


def python_is_recent_enough(
    version: tuple[int, ...], minimum: tuple[int, int] = MINIMUM_PYTHON
) -> bool:
    """True if the interpreter's major.minor version is at least the minimum."""
    return tuple(version[:2]) >= minimum


def running_in_virtual_environment(prefix: str, base_prefix: str) -> bool:
    """In a virtual environment the two prefixes differ; outside one, they match."""
    return prefix != base_prefix


def package_is_installed(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def missing_packages(
    names: Iterable[str], is_installed: Callable[[str], bool] = package_is_installed
) -> list[str]:
    """The required packages this interpreter cannot import."""
    return [name for name in names if not is_installed(name)]


def main() -> int:
    missing = missing_packages(REQUIRED_PACKAGES)
    checks = [
        (
            f"Python {sys.version_info.major}.{sys.version_info.minor} "
            "(need 3.12 or newer)",
            python_is_recent_enough(sys.version_info),
        ),
        (
            "Running inside a virtual environment",
            running_in_virtual_environment(sys.prefix, sys.base_prefix),
        ),
        (
            "Required packages "
            f"installed{': missing ' + ', '.join(missing) if missing else ''}",
            not missing,
        ),
    ]
    for label, ok in checks:
        print(f"{'OK ' if ok else 'FIX'}  {label}")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
