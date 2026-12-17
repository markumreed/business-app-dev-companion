from decimal import Decimal

from backlog import STORIES, effort_shares, must_share_ok
from requirements_list import REQUIREMENTS


def story(priority, days):
    return {
        "id": "X",
        "source": "FR-1",
        "priority": priority,
        "days": days,
        "story": "",
    }


def test_every_story_traces_to_a_requirement_or_a_named_statement():
    known = {r["id"] for r in REQUIREMENTS if r["source"].strip()} | {"PS", "SCOPE"}
    assert all(s["source"] in known for s in STORIES)


def test_every_story_follows_the_template():
    for s in STORIES:
        assert s["story"].startswith("As a")
        assert ", I want " in s["story"] and ", so that " in s["story"]


def test_wont_have_stories_are_not_counted():
    shares = effort_shares([story("Must", 6), story("Could", 4), story("Won't", None)])
    assert shares == {
        "Must": Decimal("0.6"),
        "Should": Decimal("0"),
        "Could": Decimal("0.4"),
    }


def test_exactly_sixty_percent_is_within_the_guidance():
    assert must_share_ok([story("Must", 6), story("Should", 4)])


def test_just_over_sixty_percent_is_not():
    assert not must_share_ok([story("Must", 61), story("Should", 39)])


def test_an_empty_backlog_has_no_shares():
    assert effort_shares([]) == {"Must": 0, "Should": 0, "Could": 0}


def test_promoting_us3_to_must_breaks_the_guidance():
    promoted = [dict(s, priority="Must") if s["id"] == "US-3" else s for s in STORIES]
    assert must_share_ok(STORIES) and not must_share_ok(promoted)
