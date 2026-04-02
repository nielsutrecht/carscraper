## Context

Marktplaats is a Dutch classifieds site using Next.js. Search result pages expose listing data in `__NEXT_DATA__` at `props.pageProps.searchRequestAndResponse.listings[]` — the same pattern as AutoScout24. The scraper can reuse the same Playwright-based `scrape_with_chrome(navigate_fn, js_fn)` interface.

Two search URLs (V70 and XC70):
- `https://www.marktplaats.nl/l/auto-s/volvo/f/v70+benzine/1283+473/#f:10882|constructionYearFrom:2010|PriceCentsTo:2000000`
- `https://www.marktplaats.nl/l/auto-s/volvo/f/xc70+benzine/1299+473/#constructionYearFrom:2010|PriceCentsTo:2000000`

Page N: insert `/p/N/` before the `#` fragment. 30 listings/page, max 21 pages. Total pool ~610 V70 + smaller XC70 count.

Key difference from AutoScout: Marktplaats listings include `location.latitude` and `location.longitude` directly — no geocoding needed.

## Goals / Non-Goals

**Goals:**
- Scrape V70 and XC70 gasoline listings from Marktplaats
- Match the `scrape_with_chrome` interface so `run.py` wires it in identically
- Compute distance to Utrecht from embedded lat/lon; upsert to `location_cache`
- Post-filter to enforce: year ≥ 2010, price ≤ €20,000, mileage ≤ 280,000 km, fuel = Benzine

**Non-Goals:**
- Scraping individual listing pages for extra detail
- Storing images or trust indicator data

## Decisions

### Same `scrape_with_chrome` interface
**Why**: `run.py` can call both scrapers identically. No new infrastructure needed.

### Post-filter in Python, not via URL params
Marktplaats search fragment params (`constructionYearFrom`, `PriceCentsTo`) are applied client-side by the browser JS, not server-side. The server returns the full unfiltered pool. Filtering in Python after extraction is the only reliable approach.

**Why not filter via URL**: Confirmed during exploration — a listing with `constructionYear: 2006` appeared in results despite `constructionYearFrom:2010` in the fragment.

### Location cache via lat/lon from listing
Each listing has `location.latitude` and `location.longitude`. Compute haversine distance to Utrecht (52.0907, 5.1214) inline and upsert to `location_cache` keyed on `location.cityName`.

**Why reuse `location_cache`**: Consistent with AutoScout; distance lookup in `report.py` doesn't need to know the source.

### Power from description regex
Power is not in the structured `attributes` array. Some descriptions contain `"103 kw (140 pk)"`. Extract with `re.search(r'(\d+)\s*kw', description, re.IGNORECASE)`. Accept NULL for listings without it.

### Seller type from `traits[]`
Listings with any trait containing `"DEALER"` or `"COMPANY"` → `"dealer"`. All others → `"private"`.

### Pagination cap at 20 pages
Mirrors the AutoScout cap. With ~610 V70 results and our post-filters, far fewer than 20 pages will have matching listings.

## Risks / Trade-offs

- **Fragment URL format may change** → scraper stops finding results. Mitigation: detect empty page and stop; easy to fix URL.
- **Power extraction from description is unreliable** → many NULL `power_kw` values for Marktplaats listings. Acceptable; consistent with some AutoScout listings.
- **High page count for V70** → ~21 pages × 1.5s sleep = ~30s per model. Acceptable for a manual scrape tool.
