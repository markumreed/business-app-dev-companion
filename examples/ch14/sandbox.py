"""A throwaway copy of this folder, with any expense_app version, to experiment on."""

import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUPPORT = ["policies", "conftest.py", "fake_bank.py", "bank_rates.json", "plan.py"]


@contextmanager
def copy_with(app: Path, *files: str) -> Iterator[Path]:
    """This folder's tests and support files, with the expense_app package at `app`."""
    with tempfile.TemporaryDirectory() as tmp:
        # same depth, so conftest.py finds the datasets
        copy = Path(tmp) / "examples" / HERE.name
        copy.mkdir(parents=True)
        (Path(tmp) / "datasets").symlink_to(HERE.parents[1] / "datasets")
        no_cache = shutil.ignore_patterns("__pycache__")
        shutil.copytree(app, copy / "expense_app", ignore=no_cache)
        for name in [*SUPPORT, *files]:
            source = HERE / name
            if source.is_dir():
                shutil.copytree(source, copy / name, ignore=no_cache)
            else:
                shutil.copy(source, copy / name)
        yield copy


def pytest_summary(folder: Path, *args: str) -> str:
    """pytest's last line, without the timing: for example "14 failed, 2 passed"."""
    run = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "--tb=no",
        "-p",
        "no:cacheprovider",
        *args,
    ]
    last = subprocess.run(
        run, cwd=folder, capture_output=True, text=True
    ).stdout.splitlines()[-1]
    return last.split(" in ")[0]


def passes(folder: Path, *args: str) -> bool:
    run = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *args]
    return subprocess.run(run, cwd=folder, capture_output=True).returncode == 0
