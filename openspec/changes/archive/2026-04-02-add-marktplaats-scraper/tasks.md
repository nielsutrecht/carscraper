## 1. Scraper

- [x] 1.1 Create `scrapers/marktplaats.py` with `BASE_URL`, `MODELS` dict mapping model name to search URL, and `EXTRACT_JS` that extracts `searchRequestAndResponse.listings` from `__NEXT_DATA__`
- [x] 1.2 In `EXTRACT_JS`, map each listing to the required fields: `itemId`, `vipUrl` (prepend domain), `title`, `description`, `priceInfo.priceCents/100`, `location.cityName`, `location.latitude`, `location.longitude`, attributes array (`constructionYear`, `mileage`, `fuel`, `transmission`, `body`, `model`), traits-based `sellerType`
- [x] 1.3 Add power extraction in `EXTRACT_JS`: `re.search(r'(\d+)\s*kw', description, re.IGNORECASE)` — set `powerKw` or null
- [x] 1.4 Implement `scrape_with_chrome(navigate_fn, js_fn)`: paginate using `/p/N/` URL pattern, stop on empty page or page 20, collect raw listings from JS
- [x] 1.5 Add Python post-filters: exclude listings where year < 2010, price_eur > 20000, mileage_km > 280000, or fuel_type != "Benzine"
- [x] 1.6 For each listing with lat/lon, compute haversine distance to Utrecht and call `upsert_location(cityName, lat, lon, distance_km)` from `db.py`
- [x] 1.7 Set `site = "marktplaats"` on all returned listings

## 2. Wire into run.py

- [x] 2.1 Import `scrapers.marktplaats` in `run.py`
- [x] 2.2 After AutoScout24 scrape, call `marktplaats.scrape_with_chrome(navigate_fn, js_fn)`, upsert results, and print per-scraper count

## 3. Verify

- [x] 3.1 Run `python3 run.py` and confirm Marktplaats listings appear in DB with `site = "marktplaats"`, correct fields, and distances populated in `location_cache`
- [x] 3.2 Regenerate report and confirm Marktplaats listings appear alongside AutoScout24 listings
