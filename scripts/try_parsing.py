"""Parse a file of saved flight labels and print what was extracted."""

import sys
from pathlib import Path

from flight_advisor.parsing import parse_labels

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PATH = REPO_ROOT / "data" / "samples" / "labels_tokyo.txt"


def main():
    labels_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PATH
    labels = labels_path.read_text(encoding="utf-8").splitlines()
    offers = parse_labels(labels)
    print(len(offers), "offers in", labels_path.name)
    for offer in offers:
        price = "unavailable" if offer.price_amount is None else f"{offer.price_amount:.0f} {offer.currency_name}"
        print(f"{price:>18} | {offer.stops} stop(s) | {offer.departure_time} -> {offer.arrival_time} | {offer.duration_minutes} min | {offer.airlines}")
        if offer.departure_time is None or offer.duration_minutes is None:
            print("WARNING: could not read", offer.raw_label[:80])


if __name__ == "__main__":
    main()