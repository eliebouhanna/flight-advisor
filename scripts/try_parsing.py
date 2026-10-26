"""Try the parsing functions on the saved labels, without any request."""

from pathlib import Path

from flight_advisor.parsing import parse_label

REPO_ROOT = Path(__file__).resolve().parent.parent
LABELS_PATH = REPO_ROOT / "data" / "samples" / "labels_tokyo.txt"


def main():
    labels = LABELS_PATH.read_text(encoding="utf-8").splitlines()
    for label in labels:
        print(parse_label(label))


if __name__ == "__main__":
    main()