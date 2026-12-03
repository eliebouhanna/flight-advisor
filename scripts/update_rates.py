"""Download today's ECB rates and save them in the database."""

import sys
from pathlib import Path

from flight_advisor.db import DB_PATH, connect
from flight_advisor.rates import fetch_ecb_rates, save_rates


def main():
    db_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DB_PATH
    rate_date, rates = fetch_ecb_rates()
    connection = connect(db_path)
    save_rates(connection, rate_date, rates)
    connection.close()
    print("Rates of", rate_date, "saved:", len(rates), "currencies")
    print("707 USD =", round(707 / rates["USD"]), "EUR")
    print("4709 CNY =", round(4709 / rates["CNY"]), "EUR")


if __name__ == "__main__":
    main()