"""Save the flight labels of one search for a given country and currency."""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from flight_advisor.connectors import FLIGHT_SELECTOR
from flight_advisor.google_flights import build_search_url, reject_cookies

REPO_ROOT = Path(__file__).resolve().parent.parent


def parse_args():
    parser = argparse.ArgumentParser(description="Save the flight labels of one search.")
    parser.add_argument("--destination", default="NRT")
    parser.add_argument("--date", default="2027-02-20")
    parser.add_argument("--country", required=True)
    parser.add_argument("--currency", required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    url = build_search_url("CDG", args.destination, args.date, args.country, args.currency)
    output = REPO_ROOT / "data" / "samples" / f"labels_{args.destination}_{args.country}_{args.currency}.txt"
    output.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        try:
            page = browser.new_page(locale="en-US")
            page.goto(url, timeout=30000)
            reject_cookies(page)
            flights = page.locator(FLIGHT_SELECTOR)
            flights.first.wait_for(timeout=15000)
            labels = list(dict.fromkeys(flight.get_attribute("aria-label") for flight in flights.all()))
        finally:
            browser.close()
    output.write_text("\n".join(labels) + "\n", encoding="utf-8", newline="\n")
    print(len(labels), "unique labels saved to", output)
    print(labels[0])


if __name__ == "__main__":
    main()