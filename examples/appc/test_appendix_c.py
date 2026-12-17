"""Checks for Appendix C's claims."""

import re
import subprocess
import sys
from pathlib import Path

import pytest
from conflict import RESOLVED
from sandbox import Sandbox
from start import LIMITS, started

HERE = Path(__file__).parent
SCRIPTS = ["start", "compare_and_undo", "branches", "remotes", "conflict"]
APPENDIX = HERE.parents[1] / "appendices" / "c-git.qmd"


def output(name: str) -> str:
    result = subprocess.run(
        [sys.executable, f"{name}.py"], cwd=HERE, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


@pytest.mark.parametrize("name", SCRIPTS)
def test_output_is_the_same_on_every_run(name: str) -> None:
    first = output(name)
    assert first == output(name)
    assert "/tmp" not in first  # the temporary folder's name never shows


def test_ignored_file_is_never_listed_or_committed(tmp_path: Path) -> None:
    git = Sandbox(tmp_path)
    repo = started(git)
    assert git.quiet(repo, "ls-files").split() == [
        ".gitignore",
        "README.md",
        "limits.csv",
    ]
    assert ".env" not in git.quiet(repo, "status", "--short", "--untracked-files=all")


def test_revert_restores_the_file_and_keeps_both_commits() -> None:
    text = output("compare_and_undo")
    assert "-S100.00\n" in text
    found = text.split("-S100.00\n")[1].split("$ git")[0].splitlines()
    assert [line.split(" ", 1)[1] for line in found] == [
        'Revert "Raise the receipt limit to 100.00"',
        "Raise the receipt limit to 100.00",
    ]
    assert "Theo Brandt: Raise the receipt limit" in text


def test_second_merge_has_two_parents() -> None:
    text = output("branches")
    assert "Fast-forward" in text
    assert "Merge made by the 'ort' strategy." in text
    assert "*   " in text.split("--graph\n")[1].splitlines()[0]


def test_pull_brings_in_theos_commit() -> None:
    text = output("remotes")
    assert "behind 'origin/main' by 1 commit, and can be fast-forwarded" in text
    assert text.rstrip().splitlines()[-2].endswith("Say who owns the limits")


def test_conflict_is_reported_then_resolved() -> None:
    text = output("conflict")
    assert "! [rejected]        main -> main (fetch first)" in text
    assert "fatal: Need to specify how to reconcile divergent branches." in text
    assert "CONFLICT (content): Merge conflict in limits.csv" in text
    for marker in ("<<<<<<< HEAD", "=======", ">>>>>>> "):
        assert marker in text
    assert RESOLVED != LIMITS and "strictly over (75.00 needs none)" in RESOLVED


def test_commit_ids_in_the_appendix_are_real() -> None:
    printed = "".join(output(name) for name in SCRIPTS)
    prose = re.sub(r"```.*?```", "", APPENDIX.read_text(encoding="utf-8"), flags=re.S)
    quoted = set(re.findall(r"`([0-9a-f]{7})`", prose))
    assert quoted, "the appendix quotes no commit IDs"
    assert all(commit in printed for commit in quoted), quoted
