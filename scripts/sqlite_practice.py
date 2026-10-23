import sqlite3
from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = REPO_ROOT / "data" / "practice.db"

FAKE_PRICES = [
    ("Tokyo", "2027-03-15", "2026-10-12 08:00", 742.0),
    ("Tokyo", "2027-03-15", "2026-10-12 20:00", 755.0),
    ("Singapore", "2027-03-15", "2026-10-12 08:00", 689.0),
    ("New York", "2027-03-15", "2026-10-12 08:00", 412.0),
    ("New York", "2027-03-15", "2026-10-12 20:00", 398.0),
    ("Hong Kong", "2027-03-15", "2026-10-12 08:00", 701.0),
    ("Tel Aviv", "2027-03-15", "2026-10-12 08:00", 268.0),
    ("Montreal", "2027-03-15", "2026-10-12 08:00", 455.0),
]

def main ():
    DB_PATH.parent.mkdir(exist_ok=True)
    connection = sqlite3.connect(DB_PATH)

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS prices (
            id INTEGER PRIMARY KEY,
            destination TEXT NOT NULL,
            departure_date TEXT NOT NULL,
            observed_at TEXT NOT NULL,
            price_eur REAL NOT NULL
        )
        """
    )

    connection.executemany(
        "INSERT INTO prices (destination, departure_date, observed_at, price_eur) "
        "VALUES (?, ?, ?, ?)",
        FAKE_PRICES,
    )
    connection.commit()

    rows = connection.execute(
        "SELECT destination, observed_at, price_eur FROM prices ORDER BY price_eur"
    ).fetchall()
    for row in rows:
        print(row)

    connection.close()


if __name__ == "__main__":
    main()