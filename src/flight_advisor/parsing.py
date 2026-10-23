"""Extract flight details from Google Flights aria-labels."""

import re

from datetime import datetime

PRICE_PATTERN = re.compile(r"From (\d+) euros")
STOPS_PATTERN = re.compile(r"(\d+) stops? flight")
AIRLINES_PATTERN = re.compile(r"flight with (.+?)\. Leaves")
TIME_PATTERN = re.compile(r"at (\d{1,2}:\d{2})\s([AP]M) on")
DURATION_PATTERN = re.compile(r"Total duration (\d+) hr(?: (\d+) min)?")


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

def parse_airlines(label):
    match = AIRLINES_PATTERN.search(label)
    if match is None:
        return []
    text = match.group(1).replace(", and ", ", ").replace(" and ", ", ")
    return text.split(", ")


def parse_times(label):
    times = TIME_PATTERN.findall(label)
    if len(times) != 2:
        return None, None
    converted = [datetime.strptime(f"{clock} {period}", "%I:%M %p").strftime("%H:%M") for clock, period in times]
    return converted[0], converted[1]


def parse_duration_minutes(label):
    match = DURATION_PATTERN.search(label)
    if match is None:
        return None
    hours = int(match.group(1))
    minutes = int(match.group(2) or 0)
    return hours * 60 + minutes