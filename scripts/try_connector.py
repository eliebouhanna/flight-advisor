"""Run one search with the Google Flights connector."""

from flight_advisor.connectors import GoogleFlightsConnector


def main():
    connector = GoogleFlightsConnector(headless=False)
    offers = connector.search("CDG", "NRT", "2027-03-15")
    print(len(offers), "offers from", connector.name)
    for offer in offers[:3]:
        print(offer.price_eur, offer.airlines, offer.departure_time)


if __name__ == "__main__":
    main()