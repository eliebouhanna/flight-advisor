"""Connectors: one class per website, all with the same search method."""

from abc import ABC, abstractmethod

from playwright.sync_api import sync_playwright

from flight_advisor.google_flights import build_search_url, reject_cookies
from flight_advisor.parsing import parse_labels

FLIGHT_SELECTOR = 'ul[role="list"] li [role="link"][aria-label]'


class Connector(ABC):
    name = "abstract"

    @abstractmethod
    def search(self, origin, destination, departure_date, country="FR", currency="EUR"):
        """Return the list of offers found for one search."""


class GoogleFlightsConnector(Connector):
    name = "google_flights"

    def __init__(self, headless=True):
        self.headless = headless

    def search(self, origin, destination, departure_date, country="FR", currency="EUR"):
        url = build_search_url(origin, destination, departure_date, country, currency)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            try:
                page = browser.new_page(locale="en-US")
                page.goto(url, timeout=30000)
                reject_cookies(page)
                flights = page.locator(FLIGHT_SELECTOR)
                flights.first.wait_for(timeout=15000)
                labels = [flight.get_attribute("aria-label") for flight in flights.all()]
            finally:
                browser.close()
        return parse_labels(labels)