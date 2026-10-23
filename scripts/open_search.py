"""Open one Google Flights search and save a screenshot."""

from pathlib import Path

from playwright.sync_api import sync_playwright

from flight_advisor.google_flights import build_search_url

REPO_ROOT = Path(__file__).resolve().parent.parent
SCREENSHOT_PATH = REPO_ROOT / "data" / "screenshots" / "tokyo.png"


def reject_cookies(page):
    button = page.get_by_role("button", name="Reject all")
    if button.count() > 0:
        button.first.click()
        print("Cookie banner rejected")
    else:
        print("No cookie banner")


def main():
    url = build_search_url("CDG", "NRT", "2027-03-15")
    SCREENSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(locale="en-US")
        page.goto(url)
        reject_cookies(page)
        page.wait_for_load_state("networkidle")
        page.screenshot(path=SCREENSHOT_PATH, full_page=True)
        print("Screenshot saved:", SCREENSHOT_PATH)

        text = page.inner_text("body")
        euro_lines = [line for line in text.splitlines() if "€" in line]
        print (len(euro_lines), "lines with a price")
        for line in euro_lines[:10]:
            print (line)
            
        browser.close()


if __name__ == "__main__":
    main()