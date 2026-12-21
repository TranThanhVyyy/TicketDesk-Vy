"""Capture local browser evidence after an operator supplies training credentials.

The script never writes credentials to disk or source control. It captures only
pages returned by the running local application.
"""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    base = os.environ.get("TICKETDESK_URL", "http://localhost:8000")
    username = os.environ["TICKETDESK_USERNAME"]
    password = os.environ["TICKETDESK_PASSWORD"]
    output = Path(os.environ.get("TICKETDESK_EVIDENCE_DIR", "docs/evidence/screenshots"))
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        page.goto(f"{base}/accounts/login/", wait_until="networkidle")
        page.fill("#id_username", username)
        page.fill("#id_password", password)
        page.click("button[type=submit]")
        page.wait_for_load_state("networkidle")
        for name, url in (("01-ticket-list", "/tickets/"), ("02-stats", "/tickets/stats/")):
            page.goto(f"{base}{url}", wait_until="networkidle")
            page.screenshot(path=str(output / f"{name}-1366.png"), full_page=True)
        page.set_viewport_size({"width": 375, "height": 812})
        page.goto(f"{base}/tickets/", wait_until="networkidle")
        page.screenshot(path=str(output / "03-ticket-list-375.png"), full_page=True)
        browser.close()


if __name__ == "__main__":
    main()
