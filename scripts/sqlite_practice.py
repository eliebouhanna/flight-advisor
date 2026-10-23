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
            price_eur REAL NOT NULL,
            UNIQUE (destination, departure_date, observed_at)
        )
        """
    )

    connection.executemany(
        "INSERT OR IGNORE INTO prices (destination, departure_date, observed_at, price_eur) "
        "VALUES (?, ?, ?, ?)",
        FAKE_PRICES,
    )
    connection.commit()

    rows = connection.execute(
        "SELECT destination, observed_at, price_eur FROM prices ORDER BY price_eur"
    ).fetchall()
    for row in rows:
        print(row)

    print()
    print("Tokyo only:")
    tokyo_rows = connection.execute(
        "SELECT observed_at, price_eur FROM prices "
        "WHERE destination = ? ORDER BY observed_at",
        ("Tokyo",),
    ).fetchall()
    for observed_at, price in tokyo_rows:
        print(observed_at, price)

    print()
    print("Stats by destination:")
    stats = connection.execute(
        """
        SELECT destination, COUNT(*), MIN(price_eur), ROUND(AVG(price_eur), 1)
        FROM prices 
        GROUP BY destination
        ORDER BY MIN(price_eur)
        """
    ).fetchall()
    for destination, count, min_price, avg_price in stats : 
        print (f"{destination}: {count} prices, min {min_price} EUR, average {avg_price} EUR")

    connection.close()


if __name__ == "__main__":
    main()