import pytest
from pages import page, page_count, page_off_by_one


def every_line_shown_once(show, lines, size):
    shown = [
        line for n in range(page_count(lines, size)) for line in show(lines, n, size)
    ]
    return sorted(shown) == sorted(lines)


@pytest.mark.parametrize("size", [1, 2, 3, 4, 5])
@pytest.mark.parametrize("count", [0, 1, 4, 9, 12])
def test_every_line_appears_on_exactly_one_page(count, size):
    lines = [f"L{n}" for n in range(count)]
    assert every_line_shown_once(page, lines, size)


def test_the_off_by_one_version_hides_lines():
    lines = [f"L{n}" for n in range(10)]
    assert not every_line_shown_once(page_off_by_one, lines, 4)


@pytest.mark.parametrize(("count", "pages"), [(0, 0), (1, 1), (4, 1), (5, 2), (10, 3)])
def test_page_count(count, pages):
    assert page_count(list(range(count)), 4) == pages
