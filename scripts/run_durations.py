"""Group searches into collection runs and show how long each run took."""

import sys
from datetime import datetime, timedelta
from pathlib import Path

from flight_advisor.db import DB_PATH, connect

RUN_GAP = timedelta(minutes=10)


def load_searches(connection):
    rows = connection.execute("SELECT searched_at, status FROM searches ORDER BY searched_at").fetchall()
    return [(datetime.fromisoformat(searched_at), status) for searched_at, status in rows]


def split_runs(searches):
    runs = []
    for searched_at, status in searches:
        if not runs or searched_at - runs[-1][-1][0] > RUN_GAP:
            runs.append([])
        runs[-1].append((searched_at, status))
    return runs


def main():
    db_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DB_PATH
    connection = connect(db_path)
    searches = load_searches(connection)
    connection.close()
    runs = split_runs(searches)
    print(len(runs), "runs in", db_path.name)
    for run in runs:
        start, end = run[0][0], run[-1][0]
        minutes = (end - start).total_seconds() / 60
        per_search = minutes / (len(run) - 1) if len(run) > 1 else 0
        errors = sum(1 for _, status in run if status == "error")
        print(f"{start:%Y-%m-%d %H:%M} UTC | {len(run):>3} searches | {minutes:5.1f} min | {per_search:4.2f} min/search | {errors} errors")


if __name__ == "__main__":
    main()