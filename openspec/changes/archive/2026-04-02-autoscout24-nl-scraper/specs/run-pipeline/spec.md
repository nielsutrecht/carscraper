## ADDED Requirements

### Requirement: run.py initialises the database before scraping
`run.py` SHALL call `init_db()` before invoking any scraper, ensuring the database and schema exist.

#### Scenario: Fresh run on empty database
- **WHEN** `python run.py` is executed with no existing database file
- **THEN** the database SHALL be created and the listings table SHALL be initialised before any scraper runs

### Requirement: run.py runs the AutoScout24 scraper and saves results
`run.py` SHALL launch a Playwright browser, call `scrapers.autoscout.scrape(page)`, upsert each returned listing via `upsert_listing()`, and close the browser when done.

#### Scenario: Listings are persisted after scrape
- **WHEN** `python run.py` completes successfully
- **THEN** all listings returned by the scraper SHALL exist in the database

#### Scenario: Browser is closed after scrape
- **WHEN** `python run.py` completes (success or error)
- **THEN** the Playwright browser SHALL be closed and no orphaned processes remain

### Requirement: run.py reports scrape results to stdout
`run.py` SHALL print the number of listings saved from each scraper and a total count.

#### Scenario: Output shows per-scraper count
- **WHEN** `python run.py` completes
- **THEN** stdout SHALL include a line indicating how many listings were saved from AutoScout24

### Requirement: requirements.txt documents runtime dependencies
A `requirements.txt` file at the project root SHALL list `playwright` as a dependency.

#### Scenario: Playwright listed in requirements
- **WHEN** `requirements.txt` is read
- **THEN** it SHALL contain an entry for `playwright`
