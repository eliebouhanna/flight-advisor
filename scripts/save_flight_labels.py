"""Save the aria-label of every flight on one search page."""

from pathlib import Path

from playwright.sync_api import sync_playwright

from flight_advisor.google_flights import build_search_url, reject_cookies

REPO_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = REPO_ROOT / "data" / "samples" / "labels_tokyo.txt"
FLIGHT_SELECTOR = 'ul[role="list"] li [role="link"][aria-label]'


def main():
    url = build_search_url("CDG", "NRT", "2027-03-15")
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(locale="en-US")
        page.goto(url)
        reject_cookies(page)
        flights = page.locator(FLIGHT_SELECTOR)
        flights.first.wait_for(timeout=15000)
        labels = [flight.get_attribute("aria-label") for flight in flights.all()]
        browser.close()

    OUTPUT_PATH.write_text("\n".join(labels) + "\n", encoding="utf-8", newline="\n")
    print(len(labels), "flights saved to", OUTPUT_PATH)
    for label in labels[:3]:
        print(label)
        print()


if __name__ == "__main__":
    main()