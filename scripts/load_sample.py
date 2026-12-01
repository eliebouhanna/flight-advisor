"""Load the saved Tokyo labels into a test database, without any request."""

from pathlib import Path

from flight_advisor.db import connect, save_search
from flight_advisor.parsing import parse_labels

REPO_ROOT = Path(__file__).resolve().parent.parent
LABELS_PATH = REPO_ROOT / "data" / "samples" / "labels_tokyo.txt"
TEST_DB_PATH = REPO_ROOT / "data" / "test.db"


def main():
    labels = LABELS_PATH.read_text(encoding="utf-8").splitlines()
    offers = parse_labels(labels)
    connection = connect(TEST_DB_PATH)
    search_id = save_search(connection, "sample", "CDG", "NRT", "2027-03-15", "FR", "EUR", offers)
    count = connection.execute("SELECT COUNT(*) FROM offers WHERE search_id = ?", (search_id,)).fetchone()[0]
    print("Search", search_id, "saved with", count, "offers")
    connection.close()


if __name__ == "__main__":
    main()