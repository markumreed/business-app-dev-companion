"""What the markup checks cannot see: the pages as a phone's browser lays them out.

Needs Playwright and a Chromium build (this book uses the Chrome Headless Shell that
Quarto installs), so it is not part of the test suite:

    uv run --no-project --python 3.12 --with playwright \\
        python browser_check.py [image-folder]

At a 320-pixel-wide phone screen it reports the width the page was laid out at, the
share of that width the screen shows, and the smallest field and text a person
sees. With an image folder, it also saves phone-sized screenshots of the v1.3 form
and of v1.4's preview.
"""

import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

from expense_app.preview import preview_expense
from expense_app.web_pages import entry_page, preview_page
from playwright.sync_api import sync_playwright
from session_copy import session_copy

HERE = Path(__file__).parent
SHELL = "chrome-headless-shell"
CHROME = Path.home() / ".local/share/quarto" / SHELL / f"{SHELL}-linux64" / SHELL
HOTEL = {"employee": "E-117", "date": "2027-05-07", "category": "lodging",
         "total": "689.00", "tax": "79.27", "currency": "CAD"}  # fmt: skip
MEASURE = """() => {
  const width = document.documentElement.clientWidth;
  const scale = window.screen.width / width;
  const shown = [...document.querySelectorAll(
      'input:not([type=hidden]), select, button')]
    .map(e => e.getBoundingClientRect()).filter(r => r.width > 0);
  const sizes = [...document.querySelectorAll('input, select, label, button, p, span')]
    .map(e => parseFloat(getComputedStyle(e).fontSize));
  return {width, scale,
          target: Math.min(...shown.map(r => Math.min(r.width, r.height))) * scale,
          text: Math.min(...sizes) * scale};
}"""


def pages() -> dict[str, str]:
    with session_copy() as (con, policies, rates):
        preview = preview_expense(
            con,
            policies,
            rates,
            "E-117",
            date(2027, 5, 7),
            "lodging",
            Decimal("609.73"),
            Decimal("79.27"),
            currency="CAD",
        )
    return {
        "v1.3 form": (HERE / "before_form.html").read_text(encoding="utf-8"),
        "v1.4 entry page": entry_page(HOTEL),
        "v1.4 preview": preview_page(HOTEL, preview),
    }


def main(images: Path | None) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(CHROME))
        print(f"Chrome Headless Shell {browser.version}, screen 320 CSS pixels wide")
        for name, html in pages().items():
            phone = browser.new_context(
                viewport={"width": 320, "height": 640},
                is_mobile=True,
                has_touch=True,
                device_scale_factor=2,
            )
            page = phone.new_page()
            page.set_content(html)
            m = page.evaluate(MEASURE)
            print(
                f"{name}: laid out {m['width']} px wide, "
                f"{m['scale']:.0%} shown at once;"
            )
            print(
                f"    smallest target {m['target']:.0f} px, smallest "
                f"text {m['text']:.0f} px"
            )
            phone.close()
            if images and name != "v1.4 entry page":
                shot = browser.new_context(
                    viewport={"width": 390, "height": 760},
                    is_mobile=True,
                    device_scale_factor=2,
                )
                page = shot.new_page()
                page.set_content(html)
                path = images / f"{name.replace(' ', '-').replace('.', '')}.png"
                # v1.3: one phone screen, as Jun saw it; v1.4's preview: the whole page
                page.screenshot(path=path, full_page=name != "v1.3 form")
                shot.close()
        browser.close()


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
