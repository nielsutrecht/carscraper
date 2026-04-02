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

### Requirement: listings table includes power_kw column
The `listings` table SHALL have a `power_kw INTEGER` column. `init_db()` SHALL create it on fresh databases and add it to existing databases if absent.

#### Scenario: Fresh database includes power_kw
- **WHEN** `init_db()` is called on a new database
- **THEN** the `listings` table SHALL include a `power_kw` column of type INTEGER

#### Scenario: Existing database migrated non-destructively
- **WHEN** `init_db()` is called on a database that lacks the `power_kw` column
- **THEN** the column SHALL be added with NULL as the default for existing rows

### Requirement: upsert_listing persists power_kw
`upsert_listing()` SHALL include `power_kw` in both INSERT and ON CONFLICT UPDATE clauses.

#### Scenario: power_kw saved on insert
- **WHEN** a listing dict with `power_kw=125` is upserted
- **THEN** the stored row SHALL have `power_kw = 125`

#### Scenario: power_kw updated on re-scrape
- **WHEN** a listing is upserted a second time with a different `power_kw`
- **THEN** the stored value SHALL reflect the latest scrape

### Requirement: run.py runs the Marktplaats scraper and saves results
`run.py` SHALL call `scrapers.marktplaats.scrape_with_chrome(navigate_fn, js_fn)` using the same Playwright browser page as AutoScout24, upsert each returned listing via `upsert_listing()`, and include the count in the total.

#### Scenario: Marktplaats listings persisted
- **WHEN** `python run.py` completes successfully
- **THEN** all listings returned by the Marktplaats scraper SHALL exist in the database with `site = "marktplaats"`

#### Scenario: Per-scraper count reported
- **WHEN** `python run.py` completes
- **THEN** stdout SHALL include a line indicating how many listings were saved from Marktplaats
