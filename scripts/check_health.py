"""Check that the collection ran recently and without too many errors."""

from datetime import datetime, timedelta, timezone

from flight_advisor.db import connect


def main():
    connection = connect()
    since = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(timespec="seconds")
    rows = connection.execute(
        "SELECT status, COUNT(*) FROM searches WHERE searched_at >= ? GROUP BY status", (since,)
    ).fetchall()
    last = connection.execute("SELECT MAX(searched_at) FROM searches").fetchone()[0]
    connection.close()
    counts = dict(rows)
    total = sum(counts.values())
    errors = counts.get("error", 0)
    print("Last search:", last)
    print("Last 24 h:", total, "searches,", errors, "errors")
    if total == 0:
        print("ALERT: no search in the last 24 hours")
    elif errors / total > 0.2:
        print("ALERT: more than 20 % of searches failed")
    else:
        print("OK")


if __name__ == "__main__":
    main()