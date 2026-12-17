"""Run the checks workflow's steps on this computer, as GitHub's runner would
(fictional case).

The steps run in a temporary copy of this folder, so the .venv they create is
thrown away. The two setup actions belong to GitHub: here the folder is already
checked out and uv is already installed, so the script only sets what setup-uv's
python-version input sets, UV_PYTHON.
"""

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).parent
BOOK = HERE.parents[1]


def summary(output: str) -> str:
    """One line for the step: the tool's last line, without timings."""
    installed = [line for line in output.splitlines() if line.startswith(" + ")]
    if installed:
        return f"{len(installed)} packages installed"
    lines = output.strip().splitlines()
    return re.sub(r" in [\d.]+s$", "", lines[-1]) if lines else "no problems found"


workflow = yaml.safe_load((HERE / ".github/workflows/checks.yml").read_text())
job = workflow["jobs"]["tests"]
with tempfile.TemporaryDirectory() as folder:
    repository = Path(folder) / "examples" / "ch12"
    shutil.copytree(HERE, repository, ignore=shutil.ignore_patterns("__pycache__"))
    (Path(folder) / "datasets").symlink_to(BOOK / "datasets")  # what the tests read
    shutil.copy(BOOK / "ruff.toml", folder)  # the team's lint rules
    environment = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    environment["UV_PYTHON"] = job["steps"][1]["with"]["python-version"]
    print(f'Workflow "{workflow["name"]}", job "tests", on this computer:')
    for step in job["steps"]:
        if "uses" in step:
            action = step["uses"].split("@")[0]
            print(f"  {action:<28}skipped (GitHub's setup)")
            continue
        result = subprocess.run(
            step["run"],
            shell=True,
            cwd=repository,
            env=environment,
            capture_output=True,
            text=True,
        )
        outcome = "passed" if result.returncode == 0 else "FAILED"
        detail = summary(result.stdout + result.stderr)
        print(f"  {step['name']:<28}{outcome}: {detail}")
        if result.returncode != 0:
            break
