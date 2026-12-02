"""Run one search per destination and save the results in the database."""

import logging
import random
import time
from pathlib import Path

from flight_advisor.connectors import GoogleFlightsConnector
from flight_advisor.db import connect, save_search

ORIGIN = "CDG"
DESTINATIONS = ["SIN", "JFK", "NRT", "HKG", "TLV", "YUL"]
DEPARTURE_DATE = "2027-03-15"

REPO_ROOT = Path(__file__).resolve().parent.parent
LOG_PATH = REPO_ROOT / "data" / "logs" / "collect.log"
logger = logging.getLogger("collect")


def setup_logging():
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()],
    )


def main():
    setup_logging()
    logger.info("Collection started")
    connector = GoogleFlightsConnector(headless=False)
    connection = connect()
    for destination in DESTINATIONS:
        try:
            offers = connector.search(ORIGIN, destination, DEPARTURE_DATE)
            status = "ok"
        except Exception:
            logger.exception("%s: search failed", destination)
            offers = []
            status = "error"
        save_search(connection, connector.name, ORIGIN, destination, DEPARTURE_DATE, "FR", "EUR", offers, status)
        logger.info("%s: %d offers (%s)", destination, len(offers), status)
        time.sleep(random.uniform(10, 20))
    logger.info("Collection finished")
    connection.close()


if __name__ == "__main__":
    main()