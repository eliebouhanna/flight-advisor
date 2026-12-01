"""Print a summary of the database."""

import sys
from pathlib import Path

from flight_advisor.db import DB_PATH, connect


def main():
    db_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DB_PATH
    connection = connect(db_path)
    tables = [row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    print("Database:", db_path)
    for table in tables:
        count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {count} rows")
    rows = connection.execute(
        """
        SELECT s.destination, COUNT(DISTINCT s.id), COUNT(o.id), MIN(o.price_eur)
        FROM searches AS s
        LEFT JOIN offers AS o ON o.search_id = s.id
        GROUP BY s.destination
        ORDER BY s.destination
        """
    ).fetchall()
    print()
    print("Destination | searches | offers | cheapest")
    for destination, searches, offers, cheapest in rows:
        print(f"{destination:>11} | {searches:>8} | {offers:>6} | {cheapest}")
    connection.close()


if __name__ == "__main__":
    main()