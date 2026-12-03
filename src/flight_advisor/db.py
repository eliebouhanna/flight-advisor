"""Store searches and offers in a SQLite database."""

import sqlite3
from pathlib import Path
from datetime import datetime, timezone

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DB_PATH = REPO_ROOT / "data" / "flights.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS searches (
    id INTEGER PRIMARY KEY,
    searched_at TEXT NOT NULL,
    source TEXT NOT NULL,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    departure_date TEXT NOT NULL,
    country TEXT NOT NULL,
    currency TEXT NOT NULL,
    status TEXT NOT NULL,
    offers_count INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS offers (
    id INTEGER PRIMARY KEY,
    search_id INTEGER NOT NULL REFERENCES searches(id),
    price_eur REAL,
    airlines TEXT NOT NULL,
    stops INTEGER,
    departure_time TEXT,
    arrival_time TEXT,
    duration_minutes INTEGER,
    price_amount REAL,
    currency_name TEXT,
    raw_label TEXT NOT NULL,
    UNIQUE (search_id, raw_label)
);

CREATE TABLE IF NOT EXISTS rates (
    rate_date TEXT NOT NULL,
    currency TEXT NOT NULL,
    per_eur REAL NOT NULL,
    PRIMARY KEY (rate_date, currency)
);
"""

def migrate(connection):
    columns = [row[1] for row in connection.execute("PRAGMA table_info(offers)")]
    with connection:
        if "price_amount" not in columns:
            connection.execute("ALTER TABLE offers ADD COLUMN price_amount REAL")
        if "currency_name" not in columns:
            connection.execute("ALTER TABLE offers ADD COLUMN currency_name TEXT")

def connect(db_path=DB_PATH):
    db_path.parent.mkdir(exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    migrate(connection)
    return connection

def now_utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def save_search(connection, source, origin, destination, departure_date, country, currency, offers, status="ok"):
    with connection:
        cursor = connection.execute(
            "INSERT INTO searches (searched_at, source, origin, destination, departure_date, "
            "country, currency, status, offers_count) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (now_utc(), source, origin, destination, departure_date, country, currency, status, len(offers)),
        )
        search_id = cursor.lastrowid
        connection.executemany(
            "INSERT OR IGNORE INTO offers (search_id, price_eur, airlines, stops, departure_time, "
            "arrival_time, duration_minutes, raw_label, price_amount, currency_name) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (search_id, offer.price_eur, ", ".join(offer.airlines), offer.stops,
                 offer.departure_time, offer.arrival_time, offer.duration_minutes, offer.raw_label,
                 offer.price_amount, offer.currency_name)
                for offer in offers
            ],
        )
    return search_id