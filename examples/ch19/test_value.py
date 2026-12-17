"""The value analysis as tests (fictional case).

Oracles: arithmetic by hand from estimates.py; the point estimate itself (with no
uncertainty, the simulation must give costs.py's answer to the cent); the meaning of a
share (between 0 and 1) and of a saving (no more than the time spent today, 6.9
minutes a report); OMB Circular A-94 (sunk costs are ignored); and the figure file.
"""

import contextlib
import io
import runpy
from dataclasses import replace
from decimal import Decimal

import matplotlib.image as image
import numpy as np
import simulate as sim
from costs import likely, totals
from estimates import ADOPTION, AS_IS, BUILD, OPTIONS, Option, Range, fixed
from figure import FIGURE, draw
from sensitivity import swings

BUILD_NAME = BUILD.name


def test_build_costs_what_a_hand_calculation_says():
    # Once: export 40 h and sign-in 80 h at $72; training 140 h at $38; a $5,400 server.
    once = 120 * Decimal(72) + 140 * Decimal(38) + 5400
    # Each year: 200 h at $72, 60 h at $66, $1,800 of servers, $420 of power.
    yearly = 200 * Decimal(72) + 60 * Decimal(66) + 1800 + 420
    result = totals(BUILD, likely(ADOPTION.likely))
    assert result.cost == once + 3 * yearly == Decimal("81100.00")
    assert result.cash == 5400 + 3 * (1800 + 420)


def test_build_saves_what_a_hand_calculation_says():
    reports = 7200 * Decimal("0.85") * 3  # 18,360 reports in three years
    ap = (Decimal("1.6") + Decimal("3.8")) * reports / 60 * 41
    approvers = Decimal("1.5") * reports / 60 * 68
    assert totals(BUILD, likely(ADOPTION.likely)).benefit == (ap + approvers).quantize(
        Decimal("0.01")
    )


def certain(option: Option) -> Option:
    """The option with every estimate fixed at its most likely value."""
    costs = [replace(c, hours=fixed(c.hours.likely)) for c in option.costs]
    benefits = [replace(b, minutes=fixed(b.minutes.likely)) for b in option.benefits]
    return replace(option, costs=costs, benefits=benefits)


def test_with_no_uncertainty_the_simulation_gives_the_point_estimate(monkeypatch):
    monkeypatch.setattr(sim, "ADOPTION", fixed(ADOPTION.likely))
    rng = np.random.default_rng(1)
    for option in OPTIONS:
        point = totals(option, likely(ADOPTION.likely)).net
        net = sim.net_value(certain(option), rng, 100)
        assert set(net.tolist()) == {sim.cents(point)}, option.name


def test_the_same_seed_gives_the_same_trials():
    first, second = sim.simulate(seed=7, trials=1_000), sim.simulate(7, 1_000)
    assert all(np.array_equal(first[name], second[name]) for name in first)


def test_other_seeds_change_the_answer_by_little():
    medians, losses = [], []
    for seed in range(1, 6):
        net = sim.simulate(seed=seed)[BUILD_NAME]
        medians.append(int(np.percentile(net, 50, method="lower")))
        losses.append(float(np.mean(net < 0)))
    assert max(medians) - min(medians) < 100_000  # under $1,000
    assert max(losses) - min(losses) < 0.02


def test_every_draw_stays_inside_its_estimate():
    rng = np.random.default_rng(2)
    for estimate in [ADOPTION, Range(0.5, 1.5, 3.0), Range(120, 200, 360)]:
        values = sim.draw(rng, estimate, 100_000)
        assert estimate.low <= values.min() and values.max() <= estimate.high


def test_without_the_export_the_application_loses_money():
    assert totals(AS_IS, likely(ADOPTION.likely)).net < 0
    assert totals(BUILD, likely(ADOPTION.likely)).net > 0


def test_the_largest_swings_are_what_a_pilot_can_measure():
    names = [name for name, _low, _high in swings(BUILD)[:3]]
    assert names == [
        "Approver minutes saved (Aisha)",
        "Maintenance hours a year (Kofi)",
        "Adoption: share of reports (Sam)",
    ]


def run_assistant_simulation() -> dict:
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path("assistant_simulation.py")


def test_the_assistant_draws_more_than_everyone_using_it():
    adoption = run_assistant_simulation()["adoption"]
    assert np.mean(adoption > 1) > 0.09  # 945 of 10,000 trials


def test_the_assistant_saves_more_time_than_ap_spends():
    minutes = run_assistant_simulation()["minutes_saved"]
    assert np.mean(minutes > 6.9) > 0.49 and np.any(minutes < 0)


def test_the_assistants_answer_turns_on_a_sunk_cost():
    run = run_assistant_simulation()
    running = run["annual_running_cost"] * 3
    without_sunk = (run["annual_savings"] * 3 - running) / running
    assert run["roi"].mean() < 0 < without_sunk.mean()


def test_the_figure_is_what_the_code_draws(tmp_path):
    drawn = tmp_path / "net-value.png"
    draw(drawn)
    assert np.array_equal(image.imread(drawn), image.imread(FIGURE))
