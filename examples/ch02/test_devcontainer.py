"""Checks on the dev container configuration (Chapter 2).

A configuration file is a claim about an environment. These tests check the claim
against the project: the file is valid JSON, it names the Python version the
workspace check requires, and the command it runs after creation installs from a
requirements file that exists. They do not build the container; that needs a
container engine such as Docker.
"""

import json
from pathlib import Path

from workspace_check import MINIMUM_PYTHON

HERE = Path(__file__).parent
CONFIG = json.loads(
    (HERE / ".devcontainer" / "devcontainer.json").read_text(encoding="utf-8")
)


def test_image_is_the_python_version_the_workspace_check_requires():
    image, tag = CONFIG["image"].rsplit(":", 1)
    assert image == "mcr.microsoft.com/devcontainers/python"
    assert tag == ".".join(str(part) for part in MINIMUM_PYTHON)


def test_setup_installs_the_project_requirements():
    command = CONFIG["postCreateCommand"]
    assert command == "python -m pip install -r requirements.txt"
    assert (HERE / "requirements.txt").is_file()


def test_editor_gets_the_python_extension():
    assert "ms-python.python" in CONFIG["customizations"]["vscode"]["extensions"]
