"""Try the parsing functions on the saved labels, without any request."""

from pathlib import Path

from flight_advisor.parsing import parse_airlines, parse_duration_minutes, parse_price, parse_stops, parse_times

REPO_ROOT = Path(__file__).resolve().parent.parent
LABELS_PATH = REPO_ROOT / "data" / "samples" / "labels_tokyo.txt"


def main():
    labels = LABELS_PATH.read_text(encoding="utf-8").splitlines()
    for label in labels:
        departure, arrival = parse_times(label)
        print(parse_price(label), parse_airlines(label), departure, arrival, parse_duration_minutes(label))


if __name__ == "__main__":
    main()