## ADDED Requirements

### Requirement: Scraper applies search filters for V70 and XC70
The scraper SHALL search Marktplaats NL for Volvo V70 and XC70 gasoline listings using the designated search URLs. Since Marktplaats filters are client-side only, the scraper SHALL post-filter results in Python: year ≥ 2010, price ≤ €20,000, mileage ≤ 280,000 km, fuel = Benzine.

#### Scenario: Only gasoline listings retained
- **WHEN** a page returns a listing with fuel attribute other than "Benzine"
- **THEN** that listing SHALL be excluded from results

#### Scenario: Out-of-range listings excluded
- **WHEN** a listing has year < 2010, price > €20,000, or mileage > 280,000 km
- **THEN** that listing SHALL be excluded from results

### Requirement: Scraper paginates through all result pages
The scraper SHALL iterate pages by inserting `/p/N/` before the URL fragment, stopping when a page returns no listings or page 20 is reached.

#### Scenario: Multiple pages scraped
- **WHEN** a search has results across multiple pages
- **THEN** the scraper SHALL visit each page in sequence and collect all listings

#### Scenario: Pagination stops on empty page
- **WHEN** a page returns no listings
- **THEN** the scraper SHALL stop paginating for that model

#### Scenario: Pagination capped at 20 pages
- **WHEN** the scraper reaches page 20
- **THEN** it SHALL stop regardless of whether more results exist

### Requirement: Scraper extracts required listing fields
For each listing the scraper SHALL extract: `listing_id` (itemId), `url` (vipUrl with domain prepended), `title`, `description`, `price_eur` (priceCents ÷ 100), `year` (constructionYear attribute), `mileage_km` (mileage attribute), `fuel_type` (fuel attribute), `transmission` (transmission attribute), `body_type` (body attribute), `type` (model attribute), `location` (cityName), `seller_type`, `power_kw` (from description regex). `make` SHALL be hardcoded to `"Volvo"`. `site` SHALL be `"marktplaats"`.

#### Scenario: All structured fields extracted
- **WHEN** a listing has constructionYear, mileage, fuel, transmission, body, and model attributes
- **THEN** all corresponding fields SHALL be populated with correctly parsed values

#### Scenario: Price converted from cents
- **WHEN** a listing has priceCents = 1250000
- **THEN** price_eur SHALL be 12500

#### Scenario: Missing optional fields
- **WHEN** a listing is missing one or more optional attributes
- **THEN** those fields SHALL be None and the listing SHALL still be included (subject to post-filters)

### Requirement: Seller type derived from traits
The scraper SHALL classify seller type from the listing `traits` array: any trait containing "DEALER" or "COMPANY" → `"dealer"`; otherwise → `"private"`.

#### Scenario: Dealer identified by trait
- **WHEN** a listing has a trait containing "DEALER"
- **THEN** seller_type SHALL be "dealer"

#### Scenario: Private seller has no dealer traits
- **WHEN** a listing has no traits containing "DEALER" or "COMPANY"
- **THEN** seller_type SHALL be "private"

### Requirement: Power extracted from description
The scraper SHALL attempt to extract engine power from the listing description using a case-insensitive regex for `\d+ kw`. If no match is found, `power_kw` SHALL be None.

#### Scenario: Power found in description
- **WHEN** a description contains "103 kw (140 pk)"
- **THEN** power_kw SHALL be 103

#### Scenario: Power not in description
- **WHEN** a description contains no kW value
- **THEN** power_kw SHALL be None and the listing SHALL still be saved

### Requirement: Distance to Utrecht computed from listing coordinates
Each listing includes `location.latitude` and `location.longitude`. The scraper SHALL compute haversine distance to Utrecht (52.0907°N, 5.1214°E) and upsert the result to `location_cache` keyed on `location.cityName`.

#### Scenario: Distance upserted to cache
- **WHEN** a listing has latitude and longitude
- **THEN** location_cache SHALL contain an entry for cityName with the computed distance_km

#### Scenario: Missing coordinates
- **WHEN** a listing has no latitude or longitude
- **THEN** location_cache SHALL be upserted with distance_km = None

### Requirement: Scraper follows scrape_with_chrome interface
The scraper SHALL expose `scrape_with_chrome(navigate_fn, js_fn) -> list[dict]`, accepting the same callable signatures as `scrapers/autoscout.py`.

#### Scenario: Called from run.py
- **WHEN** run.py passes Playwright navigate and evaluate callables
- **THEN** the scraper SHALL return a list of listing dicts ready for upsert_listing()
