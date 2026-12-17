"""Tests for the recommendation's documents and charts (fictional case).

A document that states facts about the code or the analysis is checked against them,
the way code is checked against its oracle.
"""

import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import charts
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np
from check_memo import load_register, numbers, problems

HERE = Path(__file__).parent
REPOSITORY = HERE.parent / "ch18"  # v1.7.1, the version the handoff describes
REGISTER = load_register(HERE / "evidence.csv")
HANDOFF = (HERE / "HANDOFF.md").read_text(encoding="utf-8")
FILE = re.compile(r"`([^`\s]+(?:/|\.(?:md|py|txt|yml|sql|json|csv))|Dockerfile)`")
ELEMENTS = [  # the pilot recommendation template's elements, in order
    "Recommended decision",
    "Business problem",
    "Proposed application",
    "Evidence supporting the recommendation",
    "Known limitations",
    "Unresolved risks",
    "Pilot participants",
    "Scope",
    "Duration",
    "Success measures",
    "Monitoring responsibilities",
    "Conditions for stopping the pilot",
    "Conditions that would change the recommendation",
    "Exact application version",
]


def read(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8")


def analysis():
    """Chapter 19's modules, from their own folder."""
    sys.path.insert(0, str(charts.ANALYSIS))
    import costs
    import estimates
    import simulate

    return costs, estimates, simulate


def test_the_teams_memo_passes_the_check():
    assert problems(read("memo.md"), REGISTER) == []


def test_the_assistants_memo_fails_on_three_numbers():
    found = problems(read("assistant_memo.md"), REGISTER)
    assert [problem.split(" is not")[0] for problem in found] == ["122", "5", "420"]


def test_a_number_needs_evidence_and_the_evidence_must_exist():
    found = problems("**Scope.** 35 people. It costs $4,779 [E99].", REGISTER)
    assert [problem.split(":")[0] for problem in found] == [
        "35 has no evidence cited",
        "E99 is not in the register",
        "4779 is not in E99",
    ]


def test_numbers_in_names_are_not_quantities():
    text = "EP-7, R-13, v1.7, and P10 are names; 17,860 on July 9, 2027 [E7] is not"
    assert numbers(text) == ["17860", "9", "2027"]


def test_the_memo_has_every_element_of_the_template_in_order():
    assert re.findall(r"^\*\*([^*]+)\.\*\*", read("memo.md"), re.M) == ELEMENTS


def test_the_register_agrees_with_the_analysis():
    costs, estimates, simulate = analysis()
    build = costs.totals(estimates.BUILD, costs.likely(estimates.ADOPTION.likely))
    for amount in [build.cost, build.benefit, build.net]:
        assert costs.dollars(amount) in REGISTER["E7"]
    assert f"{build.roi:.0%}" in REGISTER["E7"]
    pilot = costs.totals(estimates.PILOT, Decimal("0"))
    assert costs.dollars(pilot.cost) in REGISTER["E11"]
    results = simulate.simulate()
    net = results[estimates.BUILD.name]
    for value in np.percentile(net, [10, 50, 90], method="lower"):
        assert simulate.dollars(value) in REGISTER["E8"]
    assert f"{np.mean(net < 0):.0%} lose money" in REGISTER["E8"]
    for option in [estimates.AS_IS, estimates.BUY]:
        assert f"{np.mean(results[option.name] < 0):.0%}" in REGISTER["E9"]


def test_every_file_the_handoff_names_exists():
    named = FILE.findall(HANDOFF)
    missing = [
        path
        for path in named
        if not (REPOSITORY / path).exists() and not (HERE / path).exists()
    ]
    assert len(named) > 20
    assert missing == []


def test_the_handoff_states_the_released_version():
    web_app = (REPOSITORY / "expense_app" / "web_app.py").read_text(encoding="utf-8")
    released = re.search(r'^VERSION = "(.+)"', web_app, re.M)[1]
    assert re.search(r"^v(\S+), released", HANDOFF, re.M)[1] == released


def test_the_handoff_states_how_many_tests_there_are():
    stated = re.search(r"# (\d+) tests", HANDOFF)[1]
    collect = ["-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"]
    run = subprocess.run(
        [sys.executable, *collect],
        cwd=REPOSITORY,
        capture_output=True,
        text=True,
        check=True,
    )
    assert f"{stated} tests collected" in run.stdout


def test_each_decision_record_has_nygards_parts_and_its_number():
    records = sorted((HERE / "decisions").glob("*.md"))
    assert len(records) == 2
    for number, record in enumerate(records, start=1):
        text = record.read_text(encoding="utf-8")
        assert record.name.startswith(f"{number:04d}-")
        assert text.startswith(f"# {number}. ")
        parts = re.findall(r"^## (\w+)", text, re.M)
        assert parts == ["Status", "Context", "Decision", "Consequences"]


def test_the_figures_are_what_the_code_draws(tmp_path):
    charts.draw_options(tmp_path / "options.png")
    plt.close(charts.draw_dashboard(tmp_path / "dashboard.png", weeks={}))
    for name in ["options.png", "dashboard.png"]:
        drawn = mpimg.imread(tmp_path / name)
        assert np.array_equal(drawn, mpimg.imread(HERE / "figures" / name))


def test_the_dashboard_draws_weekly_results_when_there_are_some(tmp_path):
    weeks = {"Median days to payment": [15, 12, 11]}  # made up, for this test only
    fig = charts.draw_dashboard(tmp_path / "test.png", weeks)
    drawn = [len(ax.lines[-1].get_xdata()) for ax in fig.axes]
    plt.close(fig)
    assert drawn == [0, 3, 0, 0]
