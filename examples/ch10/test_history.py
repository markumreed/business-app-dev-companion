"""Chapter 10's history: two versions, one changed rule, and what history shows."""

import subprocess
import sys
from pathlib import Path

from branch_demo import history_to_first_merge
from history_tools import attempt, build, commit_of, git

HERE = Path(__file__).parent


def screen(repo: Path, tag: str) -> dict[str, str]:
    git(repo, "switch", "--quiet", "--detach", tag)
    out = subprocess.run(
        [sys.executable, "screen.py", "lines.csv"],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return {line.split()[0]: line.split()[3] for line in out.splitlines()[1:]}


def test_same_input_gives_different_approvals_in_v07_and_v08(tmp_path: Path) -> None:
    repo = build(tmp_path)
    before, after = screen(repo, "v0.7"), screen(repo, "v0.8")
    changed = {key for key in before if before[key] != after[key]}
    assert changed == {"X-1042", "X-1203"}  # lines where tax or tip reach the limit


def test_the_diff_shows_the_changed_rule(tmp_path: Path) -> None:
    repo = build(tmp_path)
    diff = git(repo, "diff", "v0.7", "v0.8", "--", "expense_model.py")
    assert "-        return expense.total_paid >= self.approval_limit" in diff
    assert "+        return _at_or_above(expense.amount, self.approval_limit)" in diff


def test_history_is_repeatable(tmp_path: Path) -> None:
    first, second = build(tmp_path / "a"), build(tmp_path / "b")
    assert commit_of(first, "Tidy up policy checks") == commit_of(
        second, "Tidy up policy checks"
    )


def test_reverted_branch_passes_its_regression_tests() -> None:
    result = subprocess.run(
        [sys.executable, "revert_fix.py"],
        cwd=HERE,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.rstrip().endswith("2 passed")


def test_deleted_secret_is_still_in_history() -> None:
    out = subprocess.run(
        [sys.executable, "leaked_secret.py"],
        cwd=HERE,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert "NOTIFY_API_KEY=" in out and "notify.env" not in out.splitlines()[0]


def test_commit_ids_quoted_in_the_chapter(tmp_path: Path) -> None:
    repo = build(tmp_path)
    assert commit_of(repo, "Tidy up policy checks") == "2994b04"
    assert git(repo, "rev-parse", "--short", "v0.8").strip() == "a1ac125"


def output_of(script: str) -> str:
    result = subprocess.run(
        [sys.executable, script], cwd=HERE, capture_output=True, text=True, check=True
    )
    return result.stdout


def test_status_shows_modified_untracked_then_staged_files() -> None:
    out = output_of("branch_demo.py")
    assert "modified:   screen.py" in out and "Untracked files:" in out
    assert "M  screen.py\nA  test_report_code.py" in out


def test_conflict_is_resolved_by_keeping_both_changes() -> None:
    out = output_of("conflict_demo.py")
    assert "CONFLICT (content): Merge conflict in screen.py" in out
    assert "4 passed" in out
    header = next(line for line in out.splitlines() if line.startswith("Screening"))
    assert "; code " in header and header.endswith(" for lines.csv")


def test_keeping_only_one_side_fails_the_other_branchs_test(tmp_path: Path) -> None:
    repo = history_to_first_merge(tmp_path)
    git(repo, "switch", "-q", "report/input-name", who="theo")
    code, _ = attempt(repo, "merge", "main", who="theo")
    assert code == 1  # the conflict
    git(repo, "checkout", "--ours", "screen.py", who="theo")  # Theo's side only
    git(repo, "add", "screen.py", who="theo")
    git(repo, "commit", "--no-edit", "-q", who="theo")
    tests = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    result = subprocess.run(tests, cwd=repo, capture_output=True, text=True)
    assert result.returncode == 1
    assert "test_header_names_the_commit" in result.stdout


def test_clone_then_fast_forward() -> None:
    out = output_of("clone_demo.py")
    assert "https://github.com/ORGANIZATION/screening.git" in out
    assert "Fast-forward" in out
