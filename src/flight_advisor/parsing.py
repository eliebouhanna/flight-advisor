"""Extract flight details from Google Flights aria-labels."""

import re

from datetime import datetime

from dataclasses import dataclass

PRICE_PATTERN = re.compile(r"From ([\d,]+) (.+?)\. ")
STOPS_PATTERN = re.compile(r"(\d+) stops? flight")
AIRLINES_PATTERN = re.compile(r"flight with (.+?)\. Leaves")
TIME_PATTERN = re.compile(r"at (\d{1,2}:\d{2})\s([AP]M) on")
DURATION_PATTERN = re.compile(r"Total duration (\d+) hr(?: (\d+) min)?")

@dataclass
class Offer :
    price_eur: float | None
    airlines: list[str]
    stops: int | None
    departure_time: str | None
    arrival_time: str | None
    duration_minutes: int | None
    raw_label: str
    price_amount: float | None = None
    currency_name: str | None = None

def parse_price_amount(label):
    match = PRICE_PATTERN.search(label)
    if match is None:
        return None, None
    amount = float(match.group(1).replace(",", ""))
    return amount, match.group(2)


def parse_price(label):
    amount, currency_name = parse_price_amount(label)
    if currency_name != "euros":
        return None
    return amount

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

def parse_label(label):
    departure_time, arrival_time = parse_times(label)
    amount, currency_name = parse_price_amount(label)
    return Offer(
        price_eur=amount if currency_name == "euros" else None,
        airlines=parse_airlines(label),
        stops=parse_stops(label),
        departure_time=departure_time,
        arrival_time=arrival_time,
        duration_minutes=parse_duration_minutes(label),
        raw_label=label,
        price_amount=amount,
        currency_name=currency_name,)

def parse_labels(labels):
    unique_labels = list(dict.fromkeys(labels))
    return [parse_label(label) for label in unique_labels]