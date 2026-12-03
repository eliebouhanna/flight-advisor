"""Connectors: one class per website, all with the same search method."""

from abc import ABC, abstractmethod
from datetime import datetime, timezone

from playwright.sync_api import sync_playwright

from flight_advisor.google_flights import build_search_url, reject_cookies
from flight_advisor.parsing import parse_labels

FLIGHT_SELECTOR = 'ul[role="list"] li [role="link"][aria-label]'
READ_LABELS_JS = "elements => elements.map(element => element.getAttribute('aria-label'))"


class Connector(ABC):
    name = "abstract"

    @abstractmethod
    def search(self, origin, destination, departure_date, country="FR", currency="EUR"):
        """Return the list of offers found for one search."""


class GoogleFlightsConnector(Connector):
    name = "google_flights"

    def __init__(self, headless=True, failure_dir=None):
        self.headless = headless
        self.failure_dir = failure_dir

    def _save_failure(self, page, label):
        if page is None or self.failure_dir is None:
            return
        self.failure_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        base = self.failure_dir / f"{label}_{stamp}"
        try:
            page.screenshot(path=f"{base}.png", full_page=True)
            (base.parent / f"{base.name}.html").write_text(page.content(), encoding="utf-8")
        except Exception:
            pass

    def _wait_until_stable(self, page, flights, checks=3, interval_ms=1000, max_wait_ms=20000):
        previous_count = -1
        stable_checks = 0
        waited_ms = 0
        while waited_ms < max_wait_ms:
            count = flights.count()
            if count == previous_count:
                stable_checks += 1
                if stable_checks >= checks:
                    return count
            else:
                stable_checks = 0
            previous_count = count
            page.wait_for_timeout(interval_ms)
            waited_ms += interval_ms
        return previous_count

    def search(self, origin, destination, departure_date, country="FR", currency="EUR"):
        url = build_search_url(origin, destination, departure_date, country, currency)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            page = None
            try:
                page = browser.new_page(locale="en-US")
                page.goto(url, timeout=30000)
                reject_cookies(page)
                flights = page.locator(FLIGHT_SELECTOR)
                flights.first.wait_for(timeout=15000)
                self._wait_until_stable(page, flights)
                labels = flights.evaluate_all(READ_LABELS_JS)
            except Exception:
                self._save_failure(page, f"{destination}_{country}_{departure_date}")
                raise
            finally:
                browser.close()
        return parse_labels(labels)