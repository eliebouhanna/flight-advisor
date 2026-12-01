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
    connection.close()


if __name__ == "__main__":
    main()