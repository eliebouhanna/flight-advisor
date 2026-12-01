"""Store searches and offers in a SQLite database."""

import sqlite3
from pathlib import Path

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
    raw_label TEXT NOT NULL,
    UNIQUE (search_id, raw_label)
);
"""


def connect(db_path=DB_PATH):
    db_path.parent.mkdir(exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    return connection