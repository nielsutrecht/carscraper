## ADDED Requirements

### Requirement: Scraper applies search filters
The scraper SHALL request AutoScout24 NL search results filtered to: make=Volvo, models V70 and XC70, fuel=gasoline (Benzine), year ≥ 2010, price ≤ €20,000, mileage ≤ 280,000 km, country=NL.

#### Scenario: Search URL includes all filters
- **WHEN** the scraper constructs a search URL for a given model
- **THEN** the URL SHALL include parameters for fuel (B), fregfrom=2010, priceto=20000, kmto=280000, cy=NL

### Requirement: Scraper paginates through all result pages
The scraper SHALL iterate through paginated result pages for each model until no listings are found or the 20-page cap is reached.

#### Scenario: Multiple pages scraped
- **WHEN** a search returns results across multiple pages
- **THEN** the scraper SHALL visit each page in sequence and collect all listings

#### Scenario: Pagination stops at 20 pages
- **WHEN** the scraper reaches page 20
- **THEN** it SHALL stop paginating regardless of whether more results exist

#### Scenario: Pagination stops on empty page
- **WHEN** a page returns no listing articles
- **THEN** the scraper SHALL stop paginating for that model

### Requirement: Scraper extracts required listing fields
For each listing card, the scraper SHALL extract: listing_id, url (without query parameters), title, year, mileage_km, price_eur, fuel_type, transmission, location, seller_type. Fields unavailable on the card SHALL be set to None.

#### Scenario: All fields present on card
- **WHEN** a listing card contains price, date, mileage, fuel, transmission, location, and seller information
- **THEN** all corresponding fields SHALL be populated with correctly parsed values

#### Scenario: Missing optional fields
- **WHEN** a listing card is missing one or more optional fields (e.g. transmission)
- **THEN** those fields SHALL be None and the listing SHALL still be saved

#### Scenario: Price parsed correctly
- **WHEN** a card shows "€ 12.750" or "€ 12.750,-"
- **THEN** price_eur SHALL be the integer 12750

#### Scenario: Mileage parsed correctly
- **WHEN** a card shows "240.000 km"
- **THEN** mileage_km SHALL be the integer 240000

#### Scenario: Year parsed from date
- **WHEN** a card shows a registration date like "02/2012"
- **THEN** year SHALL be the integer 2012

#### Scenario: Seller type classified
- **WHEN** a card shows "Particulier"
- **THEN** seller_type SHALL be "private"

#### Scenario: Dealer seller type classified
- **WHEN** a card shows a dealer name with "•" separator
- **THEN** seller_type SHALL be "dealer"

### Requirement: Scraper sets correct site identifier
Each listing dict produced by the scraper SHALL have `site` set to `"autoscout24"`.

#### Scenario: Site field on all listings
- **WHEN** any listing is returned by the scraper
- **THEN** listing["site"] SHALL equal "autoscout24"

### Requirement: Listing URLs are clean
The scraper SHALL strip query parameters from listing URLs before saving.

#### Scenario: URL stripped of tracking params
- **WHEN** a listing href contains query parameters
- **THEN** the stored url SHALL contain only the path portion (no "?...")

### Requirement: Scraper extracts engine power
The scraper SHALL extract engine power in kW from each listing. It SHALL try `vehicle.powerKw`, then `vehicle.enginePower`, then scan `vehicleDetails` for an entry whose `data` matches a kW pattern. If none yield a value, `power_kw` SHALL be `None`.

#### Scenario: Power available as vehicle.powerKw
- **WHEN** a listing has `vehicle.powerKw` set to a numeric value
- **THEN** `power_kw` SHALL be that integer value

#### Scenario: Power available as vehicle.enginePower
- **WHEN** `vehicle.powerKw` is absent but `vehicle.enginePower` is set
- **THEN** `power_kw` SHALL be the integer value of `vehicle.enginePower`

#### Scenario: Power only in vehicleDetails
- **WHEN** neither vehicle field is present but a vehicleDetails entry contains a string matching `\d+ kW`
- **THEN** `power_kw` SHALL be the integer parsed from that string

#### Scenario: Power unavailable
- **WHEN** none of the candidate fields contain power data
- **THEN** `power_kw` SHALL be `None` and the listing SHALL still be saved
