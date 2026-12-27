"""Run one search per destination and departure date, and save the results in the database."""

import argparse
import logging
import random
import time
from datetime import date, timedelta
from pathlib import Path

from flight_advisor.connectors import GoogleFlightsConnector
from flight_advisor.db import connect, save_search

ORIGIN = "CDG"
DESTINATIONS = ["SIN", "JFK", "NRT", "HKG", "TLV", "YUL"]
HOLIDAY_DATES = [(2, 20), (4, 6), (7, 1), (8, 1), (10, 18), (12, 23)]
FLEX_DESTINATIONS = ["SIN", "YUL", "JFK"]
FLEX_CENTER = (6, 5)
FLEX_DAYS = 3
REPO_ROOT = Path(__file__).resolve().parent.parent
LOG_PATH = REPO_ROOT / "data" / "logs" / "collect.log"
FAILURE_DIR = REPO_ROOT / "data" / "failures"
logger = logging.getLogger("collect")


def setup_logging():
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()],
    )


def next_occurrence(today, month, day, min_days):
    candidate = date(today.year, month, day)
    if candidate - today < timedelta(days=min_days):
        candidate = date(today.year + 1, month, day)
    return candidate


def departure_dates(today, min_days=7):
    dates = [next_occurrence(today, month, day, min_days).isoformat() for month, day in HOLIDAY_DATES]
    return sorted(dates)


def flexible_dates(today, min_days=7):
    month, day = FLEX_CENTER
    center = next_occurrence(today, month, day, min_days + FLEX_DAYS)
    return [(center + timedelta(days=offset)).isoformat() for offset in range(-FLEX_DAYS, FLEX_DAYS + 1)]


def build_plan(today):
    plan = [(destination, departure_date) for destination in DESTINATIONS for departure_date in departure_dates(today)]
    plan += [(destination, departure_date) for destination in FLEX_DESTINATIONS for departure_date in flexible_dates(today)]
    plan = list(dict.fromkeys(plan))
    random.shuffle(plan)
    return plan


def parse_args():
    parser = argparse.ArgumentParser(description="Collect flight prices.")
    parser.add_argument("--headless", action="store_true", help="run the browser without a window")
    parser.add_argument("--limit", type=int, default=None, help="maximum number of searches")
    parser.add_argument("--dry-run", action="store_true", help="print the plan without searching")
    return parser.parse_args()


def search_with_retry(connector, destination, departure_date, attempts=2):
    for attempt in range(1, attempts + 1):
        try:
            return connector.search(ORIGIN, destination, departure_date)
        except Exception:
            if attempt == attempts:
                raise
            logger.warning("%s %s: attempt %d failed, retrying", destination, departure_date, attempt)
            time.sleep(random.uniform(60, 120))


def main():
    args = parse_args()
    setup_logging()
    plan = build_plan(date.today())[: args.limit]
    logger.info("Collection started: %d searches planned", len(plan))
    if args.dry_run:
        for destination, departure_date in plan:
            print(destination, departure_date)
        return
    connector = GoogleFlightsConnector(headless=args.headless, failure_dir=FAILURE_DIR)
    connection = connect()
    for destination, departure_date in plan:
        try:
            offers = search_with_retry(connector, destination, departure_date)
            status = "ok"
        except Exception:
            logger.exception("%s %s: search failed", destination, departure_date)
            offers = []
            status = "error"
        save_search(connection, connector.name, ORIGIN, destination, departure_date, "FR", "EUR", offers, status)
        logger.info("%s %s: %d offers (%s)", destination, departure_date, len(offers), status)
        time.sleep(random.uniform(10, 20))
    logger.info("Collection finished")
    connection.close()


if __name__ == "__main__":
    main()