# DEVLOG

## October 2026 — Turning an old laptop into a data collection server (over several days)

**Done:** Checked the specs of an old laptop to use as a dedicated data collection machine: ASUS VivoBook S15 X530UN, Intel Core i7, 8 GB RAM, 64-bit processor, UEFI boot, 256 GB SSD plus a 1 TB hard drive. Created a bootable USB drive and replaced Windows with Ubuntu 26.04 LTS. Disabled sleep, including when the lid is closed, so the laptop can run continuously. Installed an SSH server and controlled the laptop remotely from my main computer.

**Issues:**
- The laptop has two internal drives: I installed Ubuntu on the SSD, which is faster and more reliable for a machine that is always on.
- I did not encrypt the disk: after a power cut, the laptop would wait for a password and the collection would stop without me knowing.
- The first reboot was blocked by the desktop session; forcing the reboot solved it.
- The laptop's local IP address is assigned by the router and may change, so it has to be checked again before connecting.

**Learned:** Ubuntu needs a 64-bit processor and enough RAM and disk space; this laptop meets all requirements comfortably. A computer can work as a server without a screen: commands typed on the main computer run on the laptop, even with its lid closed.

**Next:** Set up Git and GitHub.

## October 2026 — Git and GitHub on both machines (over several days)

**Done:** Created the private GitHub repository, set up one SSH key per machine and cloned the repository on both computers. Created this devlog on the main computer and pulled it on the data collection machine. Created a merge conflict on purpose and resolved it.

**Issues:**
- The school Wi-Fi required specific authentication settings on Linux.
- The school network blocks connections between devices, so the two computers cannot reach each other there; each one talks to GitHub directly instead.
- I pushed an unsaved version of the devlog. I turned on auto-save in VS Code and now read `git diff --staged` before every commit.
- A folder name with an apostrophe blocked the terminal. No spaces, apostrophes or accents in folder names from now on.

**Learned:** How the add / commit / push cycle works, and how to browse the commit history. I use Git Bash on Windows so that both machines understand the same commands: one command language for the whole project. A conflict happens when the same line changes on both machines; Git refuses the push so that nothing is lost, and `git pull` shows both versions to choose from. Starting every session with `git pull` avoids most conflicts.

**Next:** Set up Python on both machines.

## October 2026 — Python, virtual environments and project structure (over several days)

**Done:** Checked that both machines run Python 3.14 and created a virtual environment (`.venv`) on each of them. Split the repository into `src/flight_advisor/` (reusable code), `scripts/` (programs I run), `tests/` and `data/`. Added `data/` and `*.db` to `.gitignore`.

**Issues:**
- Ubuntu needed the `python3-venv` package before it could create virtual environments.
- A typo (`scrc` instead of `src`) put `__init__.py` in the wrong place; `ls` showed it and `mv` fixed it.

**Learned:** The same minor Python version on both machines means code written on one runs on the other. A virtual environment keeps the project's libraries separate from the system; each machine builds its own, so `.venv` never goes to GitHub. Git only tracks files, not empty folders, hence `__init__.py` and `.gitkeep`. A Python package cannot contain a hyphen (`flight-advisor` would read as a subtraction), so the repository uses a hyphen and the package an underscore. Code travels through GitHub; data stays on the machine that produces it.

**Next:** Learn SQLite.

## October 2026 — First database with SQLite (over several days)

**Done:** Wrote `scripts/sqlite_practice.py`, which creates a SQLite table, stores 8 sample prices and queries them: sorted, filtered, and grouped by destination.

**Issues:**
- Every run added the same 8 prices again. Fixed with a `UNIQUE` constraint and `INSERT OR IGNORE`.
- `CREATE TABLE IF NOT EXISTS` does not change an existing table, so I had to delete the practice database to apply the new rule.
- `Ellipsis` was printed instead of the Tokyo prices: I had left `print(...)` instead of the real code.

**Learned:** SQLite keeps the whole database in a single file, with no server, and comes with Python: simple enough for one machine writing data. Values go through `?` placeholders, never directly in the SQL text, which also prevents SQL injection. Dates are written year-month-day so that text order is chronological order. A script that can run twice without creating duplicates is idempotent.

**Next:** Open Google Flights from code.

## October 2026 — Driving a browser and building the search URL (over several days)

**Done:** Installed Playwright and Chromium, inspected Google Flights by hand, wrote `build_search_url()` and made the package installable with `pyproject.toml` and `pip install -e .`. Wrote `open_search.py`, which opens a Paris–Tokyo search, rejects the cookie banner and takes a screenshot, then read the prices from the page text.

**Issues:**
- Renaming the repository folder broke `.venv`, which stores absolute paths; packages were silently installed in the system Python. I renamed it back and recreated the environment.
- `pip install -e .` failed without an Internet connection, because pip downloads setuptools to build the package.
- Reading the whole page text mixed a summary price with real flights and silently dropped a flight with no price.

**Learned:** Google Flights builds its results with JavaScript, so a real browser is needed. Generated class names change often; `role` and `aria-label` attributes, written for screen readers, are much more stable. Each flight has an `aria-label` sentence that describes all of it. A search can be written entirely in the URL (`q`, `hl`, `gl`, `curr`). `which python` is the reliable check for the active environment, not the `(.venv)` prompt.

**Next:** Read the results flight by flight.

## October 2026 — Parsing each flight (over several days)

**Done:** Saved the `aria-label` of every flight to a sample file, so that I could work on parsing without sending new requests. Wrote `parsing.py`: one regular expression per field (price, stops, airlines, departure and arrival times, duration) and an `Offer` dataclass. Tested it on 12 flights with `try_parsing.py`.

**Issues:**
- `sort | uniq` treated identical lines as different: the file had Windows `\r\n` line endings (`cat -A` shows `^M`). Fixed by writing files with `newline="\n"`.
- Times were not matched: there was a narrow no-break space (U+202F) between the time and AM/PM. Fixed with `\s`.
- The same flight appeared twice on the page; `dict.fromkeys()` removes duplicates and keeps the order.

**Learned:** Fields that can be missing are typed `| None`, so a flight without a price is kept instead of disappearing. I always store the raw label, so the data can be parsed again if the parser ever has a bug.

**Next:** A real database and a reusable connector.

## November-December 2026 — Database, connector and first collection (over several days)

**Done:** Picked the project up again after a break, using `git log` and `git status` to see where I had stopped. Designed `data/flights.db` with two tables, `searches` and `offers`, linked by a foreign key. Wrote `save_search()`, a `Connector` base class, `GoogleFlightsConnector` and `collect.py`. Ran two collections over the 6 destinations: 12 searches, 142 flights.

**Issues:**
- The browser stayed open when a search failed. Fixed with `try / finally`.
- Google answered "Oops, something went wrong" after several searches in a row. I waited instead of retrying in a loop.
- I committed `collect.py` before the connector it depends on, so that commit did not run on its own.

**Learned:** Keeping a `searches` table means a failed search still leaves a trace. A transaction saves a search and all its flights together, or nothing. Timestamps are stored in UTC. An abstract base class forces every connector to provide the same `search()` method. `LEFT JOIN` keeps searches without flights, and `COUNT(DISTINCT ...)` avoids counting a search once per flight.

**Next:** Make the collection robust enough to run unattended.

## November-December 2026 — A collection that can run on its own (over several days)

**Done:** Replaced `print` with `logging`. Saved a screenshot and the page HTML on every failure, and added one retry after a 1–2 minute pause. Planned 6 destinations × 6 fixed departure dates (French school holidays), in random order, with `--headless`, `--limit` and `--dry-run` options. Wrote `run_collect.sh` for cron and `check_health.py`.

**Issues:**
- A Bash script with Windows line endings fails on Linux. I added `.gitattributes` to force LF and marked the script as executable in Git.
- I pasted several commands while `git diff` was still open, and the pager swallowed them. One commit message does not match its content; it was already pushed, so I left it as is. I now type commands one at a time.

**Learned:** Fixed calendar dates make it possible to follow the same flight as departure gets closer, which is what "buy in 3 weeks" needs; a random offset would break that. `logger.exception` records the full traceback. A bare `raise` lets the caller decide what to do with an error.

**Next:** Start the collector, then test whether the country changes the price.

## December 2026 — Does the country change the price? (over several days)

**Done:** Set up the collector again and ran a first headless collection. Parsed prices in any currency. Added a migration for the `offers` table and a `rates` table filled from the European Central Bank. Ran an experiment: Tokyo and New York, searched from France, the US, China, the UK, India and Japan, with France at the start and at the end as a control. Rewrote the README.

**Issues:**
- The collector's clock was months behind; Ubuntu 26.04 uses chrony, not systemd-timesyncd.
- `CERTIFICATE_VERIFY_FAILED` when downloading the ECB rates on Windows. Fixed with `certifi`'s CA bundle, without turning verification off.
- First experiment run: 6 failures and incomplete lists (7 flights instead of 21). Google Flights loads results progressively and rebuilds the list, while the connector counted flights and then read them one by one. It now waits until the count is stable for 3 seconds and reads all labels in one call. Second run: 13 of 14 searches succeeded. The same bug could affect the daily collection.
- India failed twice, both times right after "No cookie banner".

**Learned:** A migration with `ALTER TABLE ... ADD COLUMN` changes the structure without losing data; it only acts if the column is missing, and I tested it on a copy first. The same LOT flight costs 707 USD and 4709 CNY, which are both 653 € at the ECB rate: Google seems to set one price and convert it. Limitation: only the `gl` parameter changes; my IP address stays French.

**Next:** Compare markets flight by flight with France, including card fees. Install cron on the collector and pull the connector fix.