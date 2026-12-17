"""Automated accessibility checks on an expense page's HTML (fictional case).

Reads the markup only. It finds a missing label or language; it cannot tell whether a
label makes sense, whether a page reflows on a small screen, or what a screen reader
user hears. Those need a browser and a person (W3C WAI: tools "can only assist").
"""

import sys
from html.parser import HTMLParser
from pathlib import Path

CONTROLS = {"input", "select", "textarea"}
NOT_FILLED_IN = {"hidden", "submit", "button"}
MONEY = {"amount", "total", "tax", "tip"}


class Page(HTMLParser):
    """Collects what the checks need: html element, controls, labels, ids, viewport."""

    def __init__(self) -> None:
        super().__init__()
        self.lang, self.viewport, self.ids = "", "", set()
        self.controls: list[dict[str, str]] = []
        self.label_for: set[str] = set()
        self.open_labels = 0  # a control inside <label>...</label> is labeled too

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {key: value or "" for key, value in attrs}
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "meta" and a.get("name") == "viewport":
            self.viewport = a.get("content", "")
        elif tag == "label":
            self.open_labels += 1
            if a.get("for"):
                self.label_for.add(a["for"])
        elif tag in CONTROLS and a.get("type", "text") not in NOT_FILLED_IN:
            self.controls.append({**a, "wrapped": "yes" if self.open_labels else ""})

    def handle_endtag(self, tag: str) -> None:
        if tag == "label":
            self.open_labels -= 1


def check(html: str) -> list[tuple[str, str, list[str] | None]]:
    """(check, requirement's source, problems). [] passed; None: nothing to check."""
    page = Page()
    page.feed(html)
    unlabeled = [
        c.get("name", "?")
        for c in page.controls
        if not c["wrapped"] and c.get("id", "") not in page.label_for
    ]
    keypad = [
        c["name"]
        for c in page.controls
        if c.get("name") in MONEY and c.get("inputmode") != "decimal"
    ]
    described = [c for c in page.controls if c.get("aria-invalid") == "true"]
    unexplained = [
        c.get("name", "?")
        for c in described
        if not set(c.get("aria-describedby", "").split()) & page.ids
    ]
    return [
        (
            "Page language declared",
            "WCAG 3.1.1",
            [] if page.lang else ["no lang on <html>"],
        ),
        ("Every field has a label element", "WCAG 1.3.1, 4.1.2", unlabeled),
        ("Money fields open a number keypad", "MDN inputmode; not WCAG", keypad),
        (
            "Page sized to the phone's width",
            "supports WCAG 1.4.10",
            [] if "width=device-width" in page.viewport else ["no viewport meta tag"],
        ),
        (
            "Each field in error points to its message",
            "WCAG 3.3.1",
            unexplained if described else None,
        ),
    ]


def report(name: str, html: str) -> int:
    print(name)
    failures = 0
    for title, source, problems in check(html):
        failures += bool(problems)
        status = "n/a " if problems is None else "FAIL" if problems else "pass"
        print(f"  {status}  {title} ({source})")
        if problems:
            print(f"          {', '.join(problems)}")
    return failures


if __name__ == "__main__":
    for path in sys.argv[1:]:
        report(Path(path).name, Path(path).read_text(encoding="utf-8"))
