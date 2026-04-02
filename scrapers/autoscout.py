"""
AutoScout24 NL scraper.
Searches for Volvo V70 and XC70 (gasoline, 2010+, ≤€20k, ≤280kkm).
"""
import re
import time
from playwright.sync_api import Page, sync_playwright

BASE_URL = "https://www.autoscout24.nl"

SEARCH_PARAMS = (
    "atype=C&cy=NL&damaged_listing=exclude&fregfrom=2010"
    "&fuel=B&kmto=280000&priceto=20000&sort=price&ustate=N%2CU"
)

MODELS = ["v70", "xc70"]

# JavaScript run in-page to extract all listing data from a results page
_EXTRACT_JS = """
(function() {
    const articles = [...document.querySelectorAll('article')];
    const results = [];
    for (const a of articles) {
        const link = a.querySelector('a[href*="/aanbod/"]');
        if (!link) continue;
        const listing_id = a.id || a.getAttribute('data-listing-id');
        if (!listing_id) continue;
        const href = link.getAttribute('href');
        const leaves = [...a.querySelectorAll('*')]
            .filter(el => el.childElementCount === 0 && el.textContent.trim().length > 0)
            .map(el => el.textContent.trim());
        results.push({ listing_id, href, leaves });
    }
    return results;
})()
"""


def _parse_leaves(leaves: list[str], model: str) -> dict:
    """Parse the raw leaf text nodes of a listing card into structured fields."""
    price = year = mileage = fuel = transmission = location = seller = title = None

    # Filter out noise
    noise = {"Vergelijken", "Bewaar", "Details listing openen",
              "Vorige", "Volgende", "BTW verrekenbaar"}

    clean = [l for l in leaves if l not in noise and not re.match(r"^\d+ / \d+$", l)]

    for leaf in clean:
        # Price: "€ 12.750" or "€ 12.750,-"
        if price is None and re.match(r"^€\s*[\d.,]+", leaf):
            digits = re.sub(r"[^\d]", "", leaf)
            if digits:
                price = int(digits)
            continue

        # Date: "02/2012"
        if year is None and re.match(r"^\d{2}/\d{4}$", leaf):
            year = int(leaf.split("/")[1])
            continue

        # Mileage: "240.000 km"
        if mileage is None and re.match(r"^[\d.,]+ km$", leaf):
            mileage = int(re.sub(r"[^\d]", "", leaf))
            continue

        # Fuel
        if fuel is None and leaf in ("Benzine", "Diesel", "Elektrisch", "LPG", "Hybride"):
            fuel = leaf
            continue

        # Transmission
        if transmission is None and leaf in ("Handgeschakeld", "Automatisch"):
            transmission = leaf
            continue

        # Location: "NL-1234AB Stad" or "NL-1234 AB STAD"
        if location is None and re.match(r"^NL-\d", leaf):
            location = leaf
            continue

        # Seller type: "Particulier" or contains "•" (dealer name • location)
        if seller is None and ("Particulier" in leaf or "•" in leaf):
            seller = leaf
            continue

    # Title: first leaf that mentions the model make
    for leaf in clean:
        if re.search(r"Volvo", leaf, re.IGNORECASE):
            title = leaf
            break

    # Determine seller_type
    if seller and "Particulier" in seller:
        seller_type = "private"
    elif seller:
        seller_type = "dealer"
    else:
        seller_type = None

    return {
        "make": "Volvo",
        "model": model.upper(),
        "title": title,
        "year": year,
        "mileage_km": mileage,
        "price_eur": price,
        "fuel_type": fuel,
        "transmission": transmission,
        "location": location,
        "seller_type": seller_type,
    }


def scrape(page: Page) -> list[dict]:
    listings = []

    for model in MODELS:
        print(f"  [autoscout] Scraping {model.upper()}...")
        page_num = 1

        while True:
            url = f"{BASE_URL}/lst/volvo/{model}?{SEARCH_PARAMS}&page={page_num}"
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            time.sleep(1.5)  # let lazy-loaded content settle

            raw = page.evaluate(_EXTRACT_JS)
            if not raw:
                break

            for item in raw:
                parsed = _parse_leaves(item["leaves"], model)
                full_url = BASE_URL + item["href"] if item["href"].startswith("/") else item["href"]
                # Strip tracking params from URL
                full_url = full_url.split("?")[0]
                listings.append({
                    "site": "autoscout24",
                    "listing_id": item["listing_id"],
                    "url": full_url,
                    "description": None,
                    "body_type": None,
                    **parsed,
                })

            print(f"    page {page_num}: {len(raw)} listings")
            page_num += 1

            # AutoScout24 caps at 20 pages
            if page_num > 20:
                break

    return listings


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent.parent))
    from db import init_db, upsert_listing

    init_db()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        pg = browser.new_page()
        results = scrape(pg)
        browser.close()

    for listing in results:
        upsert_listing(listing)
    print(f"\nSaved {len(results)} listings from AutoScout24.")
