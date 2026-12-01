"""Run one search per destination and save the results in the database."""

import random
import time

from flight_advisor.connectors import GoogleFlightsConnector
from flight_advisor.db import connect, save_search

ORIGIN = "CDG"
DESTINATIONS = ["SIN", "JFK", "NRT", "HKG", "TLV", "YUL"]
DEPARTURE_DATE = "2027-03-15"


def main():
    connector = GoogleFlightsConnector(headless=False)
    connection = connect()
    for destination in DESTINATIONS:
        try:
            offers = connector.search(ORIGIN, destination, DEPARTURE_DATE)
            status = "ok"
        except Exception as error:
            print(f"{destination}: error: {error}")
            offers = []
            status = "error"
        save_search(connection, connector.name, ORIGIN, destination, DEPARTURE_DATE, "FR", "EUR", offers, status)
        print(f"{destination}: {len(offers)} offers ({status})")
        time.sleep(random.uniform(10, 20))
    connection.close()


if __name__ == "__main__":
    main()