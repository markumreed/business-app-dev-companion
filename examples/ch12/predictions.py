"""The CR-12 scenarios under v1.0 and v1.1, side by side (fictional case)."""

import subprocess
import sys
from pathlib import Path

from scenarios import SCENARIOS

HERE = Path(__file__).parent


def results(version: str) -> list[str]:
    run = [sys.executable, "decide.py", version, "scenarios"]
    return subprocess.run(
        run, cwd=HERE, capture_output=True, text=True, check=True
    ).stdout.split("\n")[: len(SCENARIOS)]


notes: dict[str, str] = {}


def short(result: str) -> str:
    kind, _, detail = result.partition(": ")
    if detail:  # an error or a refusal: show its kind here and its message once, below
        notes[kind] = detail
        return f"{kind} *"
    return result


before, after = results("../ch11"), results(".")
print(f"{'Scenario':<39}{'v1.0':<17}v1.1")
for (label, *_), old, new in zip(SCENARIOS, before, after, strict=True):
    flag = "changed" if old != new else ""
    print(f"{label:<39}{short(old):<17}{short(new):<17}{flag}".rstrip())
for kind, detail in notes.items():
    print(f"* {kind}: {detail}")
