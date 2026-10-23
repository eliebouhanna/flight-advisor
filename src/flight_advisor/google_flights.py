"""Build Google Flights research URLs."""

from urllib.parse import urlencode

BASE_URL = "https://www.google.com/travel/flights"

def build_search_url (origin, destination, departure_date, country="FR", currency="EUR"):
    query = f"Flights to {destination} from {origin} on {departure_date} oneway"
    params = {"q": query, "hl": "en", "gl": country, "curr": currency}
    return f"{BASE_URL}?{urlencode(params)}"