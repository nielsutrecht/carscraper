## 1. Dependencies

- [x] 1.1 Create `requirements.txt` at the project root listing `playwright`
- [x] 1.2 Verify Playwright and Chromium are installed (`playwright install chromium`)

## 2. Validate and fix autoscout.py

- [x] 2.1 Run the scraper standalone (`python scrapers/autoscout.py`) and inspect output for correctness
- [x] 2.2 Verify price parsing handles "€ 12.750" and "€ 12.750,-" formats correctly
- [x] 2.3 Verify mileage parsing handles Dutch dot-separator format (e.g. "240.000 km")
- [x] 2.4 Verify year is correctly extracted from "MM/YYYY" date strings
- [x] 2.5 Verify seller_type is "private" for "Particulier" and "dealer" for entries with "•"
- [x] 2.6 Verify listing URLs are stripped of query parameters
- [x] 2.7 Fix any parsing bugs found during validation

## 3. Create run.py

- [x] 3.1 Create `run.py` at project root that calls `init_db()` from `db.py`
- [x] 3.2 Add Playwright browser launch (headless=False, Chromium) and page creation
- [x] 3.3 Import and call `scrapers.autoscout.scrape(page)`, upsert all results via `upsert_listing()`
- [x] 3.4 Print per-scraper count and total listings saved to stdout
- [x] 3.5 Ensure browser is closed in a try/finally block

## 4. Integration test

- [x] 4.1 Run `python run.py` end-to-end and confirm listings are written to the database
- [x] 4.2 Spot-check a few rows with a quick SQLite query to verify field values
