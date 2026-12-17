"""The web form's page, its two servers, and the cost of a broad `except`."""

import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

from expense_app.domain import CATEGORIES

HERE = Path(__file__).parent
HANDLER = (HERE / "expense_app" / "web_form.py").read_text(encoding="utf-8")
# every field the handler reads, as form["date"] or form.get("tax")
READS = set(re.findall(r'form(?:\[|\.get\()"(\w+)"', HANDLER))


class FormReader(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.names: dict[str, str] = {}  # field name -> id
        self.labels: set[str] = set()  # ids that a label points to
        self.options: dict[str, list[str]] = {}
        self.form: dict[str, str] = {}
        self._select = ""
        self._in_option = False

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = dict(attrs)
        if tag == "form":
            self.form = a
        if tag in ("input", "select") and "name" in a:
            self.names[a["name"]] = a.get("id", "")
        if tag == "select":
            self._select = a["name"]
            self.options[self._select] = []
        if tag == "label":
            self.labels.add(a.get("for", ""))
        self._in_option = tag == "option"

    def handle_data(self, data: str) -> None:
        if self._in_option and data.strip():
            self.options[self._select].append(data.strip())
            self._in_option = False


def read_form() -> FormReader:
    reader = FormReader()
    reader.feed((HERE / "web" / "expense_form.html").read_text(encoding="utf-8"))
    return reader


def test_the_form_sends_only_fields_the_handler_reads() -> None:
    form = read_form()
    assert form.form == {"method": "post", "action": "/submit"}
    # "submitted" is optional; the tests set it, and the page leaves it out
    assert set(form.names) == READS - {"submitted"}


def test_the_page_is_the_one_chapter_15_studies() -> None:
    def markup(path: Path) -> str:
        text = path.read_text(encoding="utf-8")
        return text[text.index("-->") :]

    ours = markup(HERE / "web" / "expense_form.html")
    assert ours == markup(HERE.parent / "ch15" / "before_form.html")


def test_category_choices_are_the_domains_categories() -> None:
    assert sorted(read_form().options["category"]) == sorted(CATEGORIES)


def output_of(script: str) -> str:
    result = subprocess.run(
        [sys.executable, script], cwd=HERE, capture_output=True, text=True, check=True
    )
    return result.stdout


def test_both_servers_answer_the_same_requests_the_same_way() -> None:
    lines = output_of("same_form_two_servers.py").splitlines()
    standard, flask = lines[1:4], lines[5:8]
    assert standard == flask
    assert "201  Saved X-1201: 500.22 USD, approval required" in standard[1]


def test_a_broad_except_hides_a_changed_feed_and_v1_stops() -> None:
    out = output_of("swallowed_error.py")
    assert "0 saved, 2 skipped, run reported OK" in out
    assert "stopped, KeyError: 'amount'" in out
