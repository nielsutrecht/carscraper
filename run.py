"""
Entry point: initialises the database, runs all scrapers, and saves results.

Usage:
    python run.py                                  # default: V70 + XC70, 2010+, ≤€20k, ≤280k km
    python run.py --models v70,v90 --year-from 2011
    python run.py --models v70 --year-from 2012 --price-to 15000 --km-to 200000
"""
import argparse
import json
import math
import time
import urllib.parse
import urllib.request
from playwright.sync_api import sync_playwright

from db import init_db, upsert_listing, upsert_location, get_location_cache
from scrapers import autoscout, marktplaats

UTRECHT_LAT, UTRECHT_LON = 52.0907, 5.1214


def geocode(location: str) -> tuple[float, float] | None:
    query = location.strip() + ", Netherlands"
    url = (
        "https://nominatim.openstreetmap.org/search?"
        + urllib.parse.urlencode({"q": query, "format": "json", "limit": 1, "countrycodes": "nl"})
    )
    req = urllib.request.Request(url, headers={"User-Agent": "carscraper/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            results = json.loads(resp.read())
        if results:
            return float(results[0]["lat"]), float(results[0]["lon"])
    except Exception as e:
        print(f"  geocode failed for {location!r}: {e}")
    return None


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return round(R * 2 * math.asin(math.sqrt(a)), 1)


def update_location_cache(listings: list[dict]) -> None:
    cached = get_location_cache()
    new_locations = {l["location"] for l in listings if l.get("location")} - set(cached)
    if not new_locations:
        return
    print(f"Geocoding {len(new_locations)} new locations...")
    for loc in sorted(new_locations):
        coords = geocode(loc)
        if coords:
            dist = haversine_km(UTRECHT_LAT, UTRECHT_LON, coords[0], coords[1])
            upsert_location(loc, coords[0], coords[1], dist)
        else:
            upsert_location(loc, None, None, None)
        time.sleep(1.1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape car listings and save to database.")
    parser.add_argument("--models", help="Comma-separated model slugs, e.g. v70,xc70,v90")
    parser.add_argument("--year-from", type=int, help="Minimum registration year (default: 2010)")
    parser.add_argument("--price-to", type=int, help="Max price in EUR (default: 20000)")
    parser.add_argument("--km-to", type=int, help="Max mileage in km (default: 280000)")
    args = parser.parse_args()

    models = [m.strip() for m in args.models.split(",")] if args.models else None

    init_db()

    total = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        try:
            page = browser.new_page()
            listings = autoscout.scrape_with_chrome(
                navigate_fn=lambda url: page.goto(url, wait_until="load", timeout=60000),
                js_fn=lambda js: page.evaluate(js),
                models=models,
                year_from=args.year_from,
                price_to=args.price_to,
                km_to=args.km_to,
            )
            for listing in listings:
                upsert_listing(listing)
            print(f"AutoScout24: {len(listings)} listings saved.")
            total += len(listings)

            mp_listings = marktplaats.scrape_with_chrome(
                navigate_fn=lambda url: page.goto(url, wait_until="load", timeout=60000),
                js_fn=lambda js: page.evaluate(js),
                upsert_location_fn=upsert_location,
                models=models,
                year_from=args.year_from,
                price_to=args.price_to,
                km_to=args.km_to,
            )
            for listing in mp_listings:
                upsert_listing(listing)
            print(f"Marktplaats: {len(mp_listings)} listings saved.")
            total += len(mp_listings)
        finally:
            browser.close()

    update_location_cache(listings)  # geocode any AutoScout24 locations not yet cached
    print(f"\nTotal: {total} listings saved.")


if __name__ == "__main__":
    main()
