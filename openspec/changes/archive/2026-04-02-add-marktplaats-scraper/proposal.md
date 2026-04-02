## Why

AutoScout24 covers dealer stock well but Marktplaats has significantly more private seller listings for Volvo V70/XC70. Adding a Marktplaats scraper increases coverage and surfaces listings that wouldn't appear on AutoScout24.

## What Changes

- Add `scrapers/marktplaats.py` implementing `scrape_with_chrome(navigate_fn, js_fn)` — same interface as `autoscout.py`
- Extract listing data from `__NEXT_DATA__` on Marktplaats search result pages
- Post-filter results in Python (year ≥ 2010, price ≤ €20k, mileage ≤ 280k km, fuel = Benzine) since Marktplaats filters are client-side only
- Compute distance to Utrecht from lat/lon embedded in each listing, upsert to `location_cache`
- Wire scraper into `run.py` alongside AutoScout24

## Capabilities

### New Capabilities

- `marktplaats-scraper`: Scrapes Marktplaats NL for Volvo V70 and XC70 gasoline listings

### Modified Capabilities

- `run-pipeline`: Entry point now runs both AutoScout24 and Marktplaats scrapers in sequence

## Impact

- New: `scrapers/marktplaats.py`
- Modified: `run.py` — add Marktplaats scraper invocation
- No DB schema changes (all existing columns used)
