"""Download the euro reference exchange rates of the European Central Bank."""

import ssl
import urllib.request
import xml.etree.ElementTree as ET

import certifi

ECB_URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"
CURRENCY_NAMES = {
    "euros": "EUR",
    "US dollars": "USD",
    "Chinese yuan": "CNY",
    "British pounds": "GBP",
    "Indian rupees": "INR",
    "Japanese yen": "JPY",
}
SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())


def fetch_ecb_rates():
    with urllib.request.urlopen(ECB_URL, timeout=30, context=SSL_CONTEXT) as response:
        root = ET.fromstring(response.read())
    rates = {"EUR": 1.0}
    rate_date = None
    for element in root.iter():
        if "time" in element.attrib:
            rate_date = element.attrib["time"]
        if "currency" in element.attrib:
            rates[element.attrib["currency"]] = float(element.attrib["rate"])
    return rate_date, rates


def save_rates(connection, rate_date, rates):
    with connection:
        connection.executemany(
            "INSERT OR IGNORE INTO rates (rate_date, currency, per_eur) VALUES (?, ?, ?)",
            [(rate_date, currency, per_eur) for currency, per_eur in rates.items()],
        )