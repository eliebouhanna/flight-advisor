# flight-advisor

An agent that advises when, from which country and on which travel agency to buy a plane ticket from Paris.

## Goal
Flight prices change constantly. This project collects prices over time for six routes from Paris (Singapore, New York, Tokyo, Hong Kong, Tel Aviv, Montreal), detects the patterns that are statistically real, and turns them into concrete advice such as "buy in about 3 weeks" or "leave two days earlier to save 80 euros on the flight".

## How it will work
1. **Collection**: a dedicated laptop running Ubuntu records flight prices several times a day.
2. **Analysis**: statistical tests keep only the factors that have a measurable effect on prices.
3. **Advice**: a recommendation engine and a conversational interface answer questions in plain language.

# flight-advisor

A personal project to answer a simple question: **when, and from which country, should I buy a one-way flight from Paris?**

The goal is a small, almost conversational advisor that can say things like "prices on this route usually drop 3 weeks before departure", "this offer is unusually cheap" or "leaving 2 days later saves 80 €". To get there, I first need my own price history, so the project starts with a data collector.

> **Status: work in progress.** The collector and the data pipeline work. The advice part does not exist yet.

## What works today

- **Google Flights connector**: opens a search with Playwright, rejects the cookie banner, waits until the result list stops changing, and reads every flight in one go.
  On failure it saves a screenshot and the page HTML.

- **Parsing**: each result's accessible label is turned into a structured offer: price and currency, stops, airlines, departure and arrival times, duration.

- **Storage**: SQLite database with 'searches', 'offers' and 'rates' tables, plus a small migration so that old databases keep their data when the schema evolves.

- **Collection plan**: Paris (CDG) to Singapore, New York, Tokyo, Hong Kong, and Montreal, for six fixed departure dates matching French school holidays. Searches run in random order, with pauses between them and there is one retry if there is a failure.

- **Always-on collector**: an old laptop running Ubuntu, a cron job twice a day, a health check and a nightly backup of the database.
  Another possibility if I end the part of analysis before the database is operational would be to try finding a database from Google Flights itself.

- **Exchange rates**: daily reference rates from the European Central Bank. It is used to compare the different prices between the research from different countries.

## First experiment I did on the pricing: does the country I search from change the price?

Google Flights lets you pick a country ('gl') and a currency. I searched the same flights
from France, the US, China, the UK, India and Japan, a few minutes apart, with France at the start **and** at the end as a control.

Preliminary observations:

- The same LOT flight Paris–Tokyo was shown at **707 USD** on the US market and **4709 CNY** on the Chinese one.
  Converted with the ECB rate of the day, both are **653 €**.

- Across all flights common to the US and Chinese markets, the CNY/USD ratio was constant (≈ 6.66).
  Google seems to set one price and convert it, rather than price each market separately.

- Limitation: only the 'gl' parameter changes. My IP address stays French.
    If I want to find a real difference between countries, I'll have to use a VPN. I'll try to developp this functionality at the end, if the analysis already works with the research from France. 
    I will for the moment code everything as if I was searching from different countries, using the 'gl' parameter. I will after change the way of searching from different countries. 

The flight-by-flight comparison with France, including card FX fees, is the next step.

## Problems I ran into

- **Invisible characters.** Times like '7:40 PM' contained a narrow no-break space (U+202F), and files written on Windows had '\r' line endings that broke the 'uniq' command (to determine exactly how many flights did I found on each research).

- **Browser left open on errors.** When a search failed, the exception stopped the function
  before 'browser.close()' was reached, so the browser stayed open. Fixed with 'try / finally',
  which closes it whether the search succeeds or not.

- **Partial results.** Google Flights loads results progressively and rebuilds the list.
  Reading flights one by one caused timeouts and sometimes only 7 flights out of 21.
  I now wait until the count is stable for 3 seconds and read all labels in a single call.
  I found this bug thanks to the experiment, not the daily collection.

- **The collector's clock** was months behind (Ubuntu 26.04 uses chrony, not systemd-timesyncd). It caused a problem to collect the wright information.

- **SSL certificate errors.** On Windows, Python could not verify the ECB website's certificate
  ('CERTIFICATE_VERIFY_FAILED'). Instead of turning verification off, I gave Python an up-to-date
  list of trusted certificate authorities with the 'certifi' package.

## Project structure

```
src/flight_advisor/
    google_flights.py   build search URLs, handle the cookie banner
    connectors.py       one class per website, all with the same search() method
    parsing.py          turn a result label into an Offer
    db.py               SQLite schema, migration, saving a search
    rates.py            ECB exchange rates
scripts/
    collect.py          the collection run used by cron
    run_collect.sh      cron entry point (random delay, virtual env, logs)
    check_health.py     did the last 24 hours of collection go well? What percentage of error ?
    db_summary.py       quick overview of a database
    experiment.py       the country / currency experiment
    update_rates.py     download and store today's rates
    ...                 smaller scripts I used to explore the site step by step
```

## Running it

Python 3.10 or later.

```bash
python -m venv .venv                      # create a virtual environment
source .venv/bin/activate                 # activate it (Windows / Git Bash: source .venv/Scripts/activate)
pip install -e .                          # install the flight_advisor package and Playwright
python -m playwright install chromium     # download the browser Playwright controls

python scripts/collect.py --dry-run       # print the 36 planned searches without opening any page
python scripts/collect.py --limit 2       # run only two real searches, to test
python scripts/db_summary.py              # show what is in the database
```

Everything is stored in 'data/' (database, logs, failure screenshots), which is not tracked by Git.

## Next steps

1. Finish the country experiment and decide which markets to follow.
2. Let the collector run for several weeks.
3. Analyse how prices move with the time left before departure.
4. Detect unusually cheap offers and compare nearby dates (±3 days).
5. Add other sources (agencies) and a simple conversational interface.

## About this project

I built this project to learn web scraping, SQL and data analysis on a problem I care about.
I used an AI assistant as a tutor along the way; every line was typed, run and debugged by me,
and I can explain all of it.

A development log is kept in [DEVLOG.md](DEVLOG.md).

*Scraping is done at a low rate, for personal use only.*