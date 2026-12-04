# Project in progress

# flight-advisor

I want to know **when, from which country and on which agency I should buy a one-way plane ticket from Paris**.

Flight prices change all the time. The idea is to build a small advisor that I can almost talk to, and that tells me things like "buy in about 3 weeks", "this price is really rare" or "if you leave two days earlier, you save 80 €".
For that, I first need my own history of prices. So the project starts with a program that collects prices every day.

> **Status: work in progress.** The collection of prices works. The advice part is not done yet.

## How it will work

1. **Collection**: an old laptop running Ubuntu stays on at home and records flight prices twice a day.
2. **Analysis**: I keep only the things that really change the price, checked with statistical tests.
3. **Advice**: the results are turned into simple advice, and later into an interface where I can ask questions.

## What works today

- **Google Flights connector**: it opens a search with Playwright, refuses the cookies, waits until the list of flights stops moving, and then reads all the flights at once. If something fails, it saves a screenshot and the HTML of the page so I can see what happened.
- **Parsing**: each flight on the page has a sentence that describes it (its `aria-label`). I cut this sentence into pieces: price and currency, number of stops, airlines, departure and arrival times, duration.
- **Database**: SQLite, with three tables: `searches` (one line per search), `offers` (one line per flight) and `rates` (exchange rates). When I add columns, a small migration updates old databases without losing anything.
- **What I collect**: flights from Paris (CDG) to Singapore, New York, Tokyo, Hong Kong, Tel Aviv and Montreal, for six fixed departure dates during French school holidays. The searches are done in a random order, with pauses between them, and a search that fails is tried a second time.
- **The collector**: the laptop runs the collection twice a day with cron, checks every day that the collection went well, and saves a copy of the database every night.
- **Exchange rates**: I download the official rates of the European Central Bank to compare prices found in different currencies.

## First experiment: does the country I search from change the price?

On Google Flights, you can choose a country (`gl`) and a currency. I searched the same flights from France, the US, China, the UK, India and Japan, a few minutes apart. I searched from France at the beginning **and** at the end, to see how much prices move on their own during the test.

What I saw for now:

- The same LOT flight Paris–Tokyo costs **707 USD** on the American page and **4709 CNY** on the Chinese one. With the ECB rate of the day, both are **653 €**.
- For all the flights found on both the American and the Chinese pages, the price in yuans divided by the price in dollars is always about 6.66. So Google seems to have one price and only convert it, not a different price for each country.
- Limit of the test: only the `gl` parameter changes, my IP address is still French. To see a real difference between countries, I would need a VPN. I will try this at the end, once the analysis works with searches from France. For now, my code chooses the country with `gl`, so that later I only have to change the way the search is made.

Next step: compare every flight with the same flight in France, counting the fees my bank card takes when I pay in another currency.

## Problems I ran into

- **Invisible characters.** In times like `7:40 PM`, the space before `PM` was not a normal space but a narrow no-break space (U+202F), so my pattern did not find the times. And files written on Windows ended their lines with `\r\n`, so `uniq` (which I used to count how many different flights each search found) saw the same flight as two different ones.
- **The browser stayed open after an error.** When a search failed, the error stopped the function before `browser.close()`. I fixed it with `try / finally`: the `finally` part always runs, error or not, so the browser is always closed.
- **Missing flights.** Google Flights shows the results little by little and rebuilds the list while it loads. My code counted the flights and then read them one by one, so the list sometimes changed in between: timeouts, or only 7 flights instead of 21. Now I wait until the number of flights stays the same for 3 seconds, and I read all of them in one go. I found this bug thanks to the experiment.
- **The laptop's clock** was months late (Ubuntu 26.04 uses chrony and not systemd-timesyncd), so every search would have been saved with a wrong time.
- **SSL certificate error.** On Windows, Python could not check the certificate of the ECB website (`CERTIFICATE_VERIFY_FAILED`). I did not turn the check off, because then Python would trust any website. Instead, I gave Python a complete list of trusted certificate authorities with the `certifi` package.

## Project structure

```
src/flight_advisor/
    google_flights.py   builds the search address, handles the cookie banner
    connectors.py       one class per website, all with the same search() method
    parsing.py          turns the sentence of a flight into an Offer
    db.py               database tables, migration, saving a search
    rates.py            ECB exchange rates
scripts/
    collect.py          the collection run by cron
    run_collect.sh      what cron starts (random delay, virtual environment, logs)
    check_health.py     did the last 24 hours go well? what share of searches failed?
    db_summary.py       quick look at what is in a database
    experiment.py       the country / currency experiment
    update_rates.py     downloads and saves today's rates
    ...                 smaller scripts I used to discover the website step by step
```

## Running it

Python 3.10 or later.

```bash
python -m venv .venv                      # create a virtual environment
source .venv/bin/activate                 # turn it on (Windows / Git Bash: source .venv/Scripts/activate)
pip install -e .                          # install my package, Playwright and certifi
python -m playwright install chromium     # download the browser that Playwright controls

python scripts/collect.py --dry-run       # show the 36 planned searches without opening any page
python scripts/collect.py --limit 2       # do only two real searches, to test
python scripts/db_summary.py              # show what is in the database
```

Everything (database, logs, screenshots of failures) is saved in `data/`, which Git ignores.

## Next steps

1. Let the collector run for several weeks.
2. Look at how prices change as the departure gets closer. If my own data takes too long to build up, I could start with a public dataset of flight prices.
3. Find prices that are unusually low, and compare with the days around (±3 days).
4. Add other websites (agencies), try a VPN for real countries, and make a simple interface to ask questions.

## About this project

I made this project to learn web scraping, SQL and data analysis on a problem I care about.
I used an AI assistant as a tutor along the way. I typed, ran and debugged every line myself, and I can explain all of it.

What I did step by step is in [DEVLOG.md].

*Searches are done slowly and only for personal use.*