"""
Marktplaats NL scraper.
Searches for Volvo V70 and XC70 (gasoline, 2010+, ≤€20k, ≤280k km).

Extracts listing data from __NEXT_DATA__ (no DOM parsing needed).
Filters are client-side on Marktplaats, so post-filtering is applied in Python.
"""
import math
import time

BASE_URL = "https://www.marktplaats.nl"

DEFAULT_MODELS = ["v70", "xc70"]
DEFAULT_YEAR_FROM = 2010
DEFAULT_PRICE_TO = 20000
DEFAULT_KM_TO = 280000

# Known category paths per model (model_id+fuel_id give tighter results on Marktplaats)
_KNOWN_PATHS = {
    "v70":  "/l/auto-s/volvo/f/v70+benzine/1283+473/",
    "xc70": "/l/auto-s/volvo/f/xc70+benzine/1299+473/",
}


def _model_path(model: str, year_from: int, price_to: int) -> str:
    """Build a Marktplaats search path for a given model and filters."""
    price_cents = price_to * 100
    fragment = f"constructionYearFrom:{year_from}|PriceCentsTo:{price_cents}"
    base = _KNOWN_PATHS.get(model.lower(), f"/l/auto-s/volvo/f/{model.lower()}+benzine/")
    return f"{base}#{fragment}"

UTRECHT_LAT, UTRECHT_LON = 52.0907, 5.1214

# JavaScript to extract listings from __NEXT_DATA__ on a Marktplaats search results page
EXTRACT_JS = """
(function() {
    var nd = window.__NEXT_DATA__;
    if (!nd) return [];
    var sar = nd.props && nd.props.pageProps && nd.props.pageProps.searchRequestAndResponse;
    if (!sar || !sar.listings) return [];

    return sar.listings.map(function(l) {
        // Attributes array to dict
        var attrs = {};
        (l.attributes || []).forEach(function(a) { attrs[a.key] = a.value; });

        // Price
        var price = null;
        if (l.priceInfo && l.priceInfo.priceCents) {
            price = Math.round(l.priceInfo.priceCents / 100);
        }

        // Mileage
        var mileage = null;
        if (attrs.mileage) {
            var km = parseInt(attrs.mileage, 10);
            if (!isNaN(km)) mileage = km;
        }

        // Year
        var year = null;
        if (attrs.constructionYear) {
            var y = parseInt(attrs.constructionYear, 10);
            if (!isNaN(y)) year = y;
        }

        // Seller type from traits
        var traits = l.traits || [];
        var isDealer = traits.some(function(t) {
            return t.indexOf('DEALER') !== -1 || t.indexOf('COMPANY') !== -1;
        });

        // Location
        var cityName = l.location && l.location.cityName || null;
        var lat = l.location && l.location.latitude || null;
        var lon = l.location && l.location.longitude || null;

        // URL
        var url = l.vipUrl ? 'https://www.marktplaats.nl' + l.vipUrl : null;

        // Power from description (e.g. "103 kw (140 pk)")
        var powerKw = null;
        var desc = l.description || '';
        var kwMatch = desc.match(/(\d+)\s*kw/i);
        if (kwMatch) powerKw = parseInt(kwMatch[1], 10);

        return {
            listing_id:   l.itemId,
            url:          url,
            title:        l.title || null,
            description:  l.description || null,
            price_eur:    price,
            year:         year,
            mileage_km:   mileage,
            fuel_type:    attrs.fuel || null,
            transmission: attrs.transmission || null,
            body_type:    attrs.body || null,
            type:         attrs.model || null,
            make:         'Volvo',
            location:     cityName,
            lat:          lat,
            lon:          lon,
            seller_type:  isDealer ? 'dealer' : 'private',
            power_kw:     powerKw,
        };
    });
})()
"""


def _haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return round(R * 2 * math.asin(math.sqrt(a)), 1)


def _passes_filters(l, year_from, price_to, km_to):
    if l.get("fuel_type") and l["fuel_type"] != "Benzine":
        return False
    if l.get("year") and l["year"] < year_from:
        return False
    if l.get("price_eur") and l["price_eur"] > price_to:
        return False
    if l.get("mileage_km") and l["mileage_km"] > km_to:
        return False
    return True


def scrape_with_chrome(
    navigate_fn,
    js_fn,
    upsert_location_fn=None,
    models: list[str] | None = None,
    year_from: int | None = None,
    price_to: int | None = None,
    km_to: int | None = None,
) -> list[dict]:
    """
    Scrape Marktplaats using Chrome browser functions.

    Args:
        navigate_fn: callable(url) -> None
        js_fn:       callable(js)  -> result
        upsert_location_fn: optional callable(location, lat, lon, distance_km) for caching distances
        models: list of model names, e.g. ["v70", "xc70"]. Defaults to DEFAULT_MODELS.
        year_from: minimum construction year. Defaults to DEFAULT_YEAR_FROM.
        price_to: max price in EUR. Defaults to DEFAULT_PRICE_TO.
        km_to: max mileage in km. Defaults to DEFAULT_KM_TO.

    Returns list of listing dicts ready for upsert_listing().
    """
    models = models or DEFAULT_MODELS
    year_from = year_from or DEFAULT_YEAR_FROM
    price_to = price_to or DEFAULT_PRICE_TO
    km_to = km_to or DEFAULT_KM_TO

    model_paths = {m.upper(): _model_path(m, year_from, price_to) for m in models}

    all_listings = []

    for model, path in model_paths.items():
        print(f"  [marktplaats] Scraping {model}...")

        for page_num in range(1, 21):
            if page_num == 1:
                url = BASE_URL + path
            else:
                # Insert /p/N/ before the # fragment
                if "#" in path:
                    pre, fragment = path.split("#", 1)
                    paged_path = pre.rstrip("/") + f"/p/{page_num}/#{fragment}"
                else:
                    paged_path = path.rstrip("/") + f"/p/{page_num}/"
                url = BASE_URL + paged_path

            navigate_fn(url)
            time.sleep(1.5)

            raw = js_fn(EXTRACT_JS)
            if not raw:
                print(f"    page {page_num}: no listings, stopping")
                break

            kept = []
            for listing in raw:
                if not _passes_filters(listing, year_from, price_to, km_to):
                    continue

                # Compute and cache distance to Utrecht
                lat, lon = listing.pop("lat", None), listing.pop("lon", None)
                if lat and lon and upsert_location_fn and listing.get("location"):
                    dist = _haversine_km(UTRECHT_LAT, UTRECHT_LON, lat, lon)
                    upsert_location_fn(listing["location"], lat, lon, dist)

                listing["site"] = "marktplaats"
                kept.append(listing)

            print(f"    page {page_num}: {len(raw)} total, {len(kept)} kept after filters")
            all_listings.extend(kept)

            if len(raw) < 30:
                break  # last page

    return all_listings
