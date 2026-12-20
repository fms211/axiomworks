"""Render the two original vector sources locally. Development requires Python Playwright."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets"
ICON = ROOT / "plugins/axiomworks/assets/icon.png"


def main():
    ICON.parent.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("AW_CHROME"), headless=True
        )
        page = browser.new_page(viewport={"width": 1700, "height": 540})
        for name, target in (("icon", ICON), ("axiomworks", ART / "axiomworks.png")):
            svg = (ART / "source" / (name + ".svg")).read_text(encoding="utf-8")
            page.set_content("<style>body{margin:0}svg{display:block}</style>" + svg)
            page.locator("svg").screenshot(path=str(target), omit_background=True)
        browser.close()


if __name__ == "__main__":
    main()
