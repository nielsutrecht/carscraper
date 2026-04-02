## Why

The AutoScout24 NL scraper (`scrapers/autoscout.py`) exists with a Playwright implementation but cannot be run as part of the full pipeline — there is no `run.py` entry point to orchestrate it. The scraper also needs validation that the page-parsing logic correctly extracts structured listing data.

## What Changes

- Add `run.py` — entry point that initialises the DB, launches a Playwright browser, runs all scrapers, and upserts results into the database
- Validate and fix `scrapers/autoscout.py` as needed — ensure the Playwright-based scraper correctly filters, paginates, and extracts listing fields (year, price, mileage, fuel, transmission, location, seller type, title)
- Add `requirements.txt` (or equivalent) capturing the `playwright` dependency

## Capabilities

### New Capabilities

- `autoscout24-scraper`: Scrapes AutoScout24 NL for Volvo V70/XC70 listings (year ≥ 2010, gasoline, price ≤ €20,000, mileage ≤ 280,000 km) using Playwright, extracting all required listing fields and upserting them into the local SQLite database via `db.py`
- `run-pipeline`: Single entry-point (`run.py`) that orchestrates all scrapers, initialises the database, and reports how many listings were saved

### Modified Capabilities

<!-- None — no existing spec requirements are changing -->

## Impact

- New file: `run.py`
- New file: `requirements.txt`
- Existing file under review/fix: `scrapers/autoscout.py`
- No schema changes to `db.py`
- Runtime dependency: `playwright` (with Chromium browser installed)
