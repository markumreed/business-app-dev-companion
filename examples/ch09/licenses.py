"""What each package declares as its license (Chapter 9): the project's development
tools and the dependency the agent tried to add. Reads installed metadata only."""

from importlib.metadata import PackageNotFoundError, metadata

PACKAGES = ["pytest", "ruff", "python-dateutil"]


def declared_license(name: str) -> str:
    try:
        info = metadata(name)
    except PackageNotFoundError:
        return "not installed"
    return info.get("License-Expression") or info.get("License") or "not declared"


if __name__ == "__main__":
    for name in PACKAGES:
        print(f"{name:<17}{declared_license(name)}")
