## ADDED Requirements

### Requirement: run.py runs the Marktplaats scraper and saves results
`run.py` SHALL call `scrapers.marktplaats.scrape_with_chrome(navigate_fn, js_fn)` using the same Playwright browser page as AutoScout24, upsert each returned listing via `upsert_listing()`, and include the count in the total.

#### Scenario: Marktplaats listings persisted
- **WHEN** `python run.py` completes successfully
- **THEN** all listings returned by the Marktplaats scraper SHALL exist in the database with `site = "marktplaats"`

#### Scenario: Per-scraper count reported
- **WHEN** `python run.py` completes
- **THEN** stdout SHALL include a line indicating how many listings were saved from Marktplaats
