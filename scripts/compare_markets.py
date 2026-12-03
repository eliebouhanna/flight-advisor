"""Compare, flight by flight, the price in euros of each market with France."""

import statistics
from collections import defaultdict
from pathlib import Path

from flight_advisor.db import connect
from flight_advisor.rates import CURRENCY_NAMES

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPERIMENT_DB = REPO_ROOT / "data" / "experiment.db"
CARD_FEE = 0.02


def load_rates(connection):
    rate_date = connection.execute("SELECT MAX(rate_date) FROM rates").fetchone()[0]
    rows = connection.execute("SELECT currency, per_eur FROM rates WHERE rate_date = ?", (rate_date,)).fetchall()
    return dict(rows)


def load_prices(connection, rates):
    rows = connection.execute(
        """
        SELECT s.id, s.destination, s.country, o.airlines, o.departure_time, o.price_amount, o.currency_name
        FROM searches AS s
        JOIN offers AS o ON o.search_id = s.id
        WHERE s.status = 'ok' AND o.price_amount IS NOT NULL
        ORDER BY s.id
        """
    ).fetchall()
    prices = defaultdict(dict)
    currencies = {}
    for search_id, destination, country, airlines, departure_time, amount, currency_name in rows:
        code = CURRENCY_NAMES.get(currency_name)
        if code not in rates:
            print("Unknown currency, skipped:", currency_name)
            continue
        key = (search_id, destination, country)
        prices[key][(airlines, departure_time)] = amount / rates[code]
        currencies[key] = code
    return prices, currencies


def main():
    connection = connect(EXPERIMENT_DB)
    rates = load_rates(connection)
    prices, currencies = load_prices(connection, rates)
    connection.close()

    for destination in sorted({key[1] for key in prices}):
        searches = sorted(key for key in prices if key[1] == destination)
        france = [key for key in searches if key[2] == "FR"]
        if not france:
            print(destination, ": no French search, skipped")
            continue
        start, end = france[0], france[-1]
        print(f"{destination} (reference: first French search, {len(prices[start])} flights)")
        for key in searches:
            if key == start:
                continue
            common = prices[start].keys() & prices[key].keys()
            label = "FR (end, control)" if key == end else key[2]
            if not common:
                print(f"  {label:>18}: no flight in common")
                continue
            ratios = [prices[key][flight] / prices[start][flight] for flight in common]
            gap = statistics.median(ratios) - 1
            fee = CARD_FEE if currencies[key] != "EUR" else 0
            gap_with_fee = (1 + gap) * (1 + fee) - 1
            print(
                f"  {label:>18}: {len(common):>2} flights in common | "
                f"median {100 * gap:+.1f} % | with card fee {100 * gap_with_fee:+.1f} % | "
                f"range {100 * (min(ratios) - 1):+.1f} to {100 * (max(ratios) - 1):+.1f} %"
            )


if __name__ == "__main__":
    main()