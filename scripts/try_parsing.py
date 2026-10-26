"""Try the parsing functions on the saved labels, without any request."""

from pathlib import Path

from flight_advisor.parsing import parse_labels

REPO_ROOT = Path(__file__).resolve().parent.parent
LABELS_PATH = REPO_ROOT / "data" / "samples" / "labels_tokyo.txt"


def main():
    labels = LABELS_PATH.read_text(encoding="utf-8").splitlines()
    offers = parse_labels(labels)
    print(len(labels), "labels,", len(offers), "unique offers")
    for offer in offers:
        price = "unavailable" if offer.price_eur is None else f"{offer.price_eur:.0f} EUR"
        print(f"{price:>12} | {offer.stops} stop(s) | {offer.departure_time}-{offer.arrival_time} | "
              f"{offer.duration_minutes} min | {', '.join(offer.airlines)}")
        if None in (offer.stops, offer.departure_time, offer.arrival_time, offer.duration_minutes):
            print("  WARNING: incomplete offer:", offer.raw_label)


if __name__ == "__main__":
    main()