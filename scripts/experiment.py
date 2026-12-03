"""Search the same flights from several countries and save them in a separate database."""

import random
import time
from pathlib import Path

from flight_advisor.connectors import GoogleFlightsConnector
from flight_advisor.db import connect, save_search
from flight_advisor.rates import fetch_ecb_rates, save_rates

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPERIMENT_DB = REPO_ROOT / "data" / "experiment.db"
ROUTES = [("NRT", "2027-02-20"), ("JFK", "2027-04-06")]
MARKETS = [("FR", "EUR"), ("US", "USD"), ("CN", "CNY"), ("GB", "GBP"), ("IN", "INR"), ("JP", "JPY"), ("FR", "EUR")]


def main():
    connection = connect(EXPERIMENT_DB)
    rate_date, rates = fetch_ecb_rates()
    save_rates(connection, rate_date, rates)
    connector = GoogleFlightsConnector(headless=False, failure_dir=REPO_ROOT / "data" / "failures" / "experiment")    
    for destination, departure_date in ROUTES:
        for country, currency in MARKETS:
            try:
                offers = connector.search("CDG", destination, departure_date, country, currency)
                status = "ok"
            except Exception as error:
                print(destination, country, "error:", error)
                offers, status = [], "error"
            save_search(connection, connector.name, "CDG", destination, departure_date, country, currency, offers, status)
            names = sorted({offer.currency_name for offer in offers if offer.currency_name})
            print(destination, country, currency, len(offers), "offers", names)
            time.sleep(random.uniform(20, 40))
    connection.close()


if __name__ == "__main__":
    main()