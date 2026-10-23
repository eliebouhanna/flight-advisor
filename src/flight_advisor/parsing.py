"""Extract flight details from Google Flights aria-labels."""

import re

PRICE_PATTERN = re.compile(r"From (\d+) euros")
STOPS_PATTERN = re.compile(r"(\d+) stops? flight")


def parse_price(label):
    match = PRICE_PATTERN.search(label)
    if match is None:
        return None
    return float(match.group(1))


def parse_stops(label):
    if "Nonstop" in label:
        return 0
    match = STOPS_PATTERN.search(label)
    if match is None:
        return None
    return int(match.group(1))