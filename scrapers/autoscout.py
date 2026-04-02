"""
AutoScout24 NL scraper.
Searches for Volvo models (gasoline, configurable year/price/mileage filters).

Extracts listing data from __NEXT_DATA__ (no DOM parsing needed).
Designed to run against the live Chrome browser via mcp__Claude_in_Chrome tools.
"""
import time

BASE_URL = "https://www.autoscout24.nl"

DEFAULT_MODELS = ["v70", "xc70"]
DEFAULT_YEAR_FROM = 2010
DEFAULT_PRICE_TO = 20000
DEFAULT_KM_TO = 280000

# JavaScript to extract all listings from __NEXT_DATA__ on a results page
EXTRACT_JS = """
(function() {
    const pp = window.__NEXT_DATA__ && window.__NEXT_DATA__.props && window.__NEXT_DATA__.props.pageProps;
    if (!pp || !pp.listings) return { listings: [], numberOfPages: 0 };

    const listings = pp.listings.map(l => {
        // Parse year from vehicleDetails
        let year = null;
        if (l.vehicleDetails) {
            const cal = l.vehicleDetails.find(d => d.iconName === 'calendar');
            if (cal && cal.data) {
                const m = cal.data.match(/(\d{4})/);
                if (m) year = parseInt(m[1]);
            }
        }

        // Parse mileage (e.g. "253.443 km" -> 253443)
        let mileage = null;
        const mileageStr = l.vehicle && l.vehicle.mileageInKm;
        if (mileageStr) {
            const digits = mileageStr.replace(/[^0-9]/g, '');
            if (digits) mileage = parseInt(digits);
        }

        // Parse price (e.g. "€ 3.450" -> 3450)
        let price = null;
        const priceStr = l.price && l.price.priceFormatted;
        if (priceStr) {
            const digits = priceStr.replace(/[^0-9]/g, '');
            if (digits) price = parseInt(digits);
        }

        // Seller type
        const sellerType = l.seller && l.seller.type === 'Private' ? 'private' : 'dealer';

        // Location
        const loc = l.location;
        const location = loc ? [loc.zip, loc.city].filter(Boolean).join(' ') : null;

        // URL
        const url = l.url ? (l.url.startsWith('/') ? 'https://www.autoscout24.nl' + l.url : l.url) : null;

        // Title from modelVersionInput
        const title = l.vehicle && l.vehicle.modelVersionInput
            ? ('Volvo ' + (l.vehicle.variant || l.vehicle.model) + ' ' + l.vehicle.modelVersionInput)
            : null;

        // Engine power in kW
        let powerKw = null;
        if (l.vehicle && l.vehicle.powerKw != null) {
            powerKw = parseInt(l.vehicle.powerKw);
        } else if (l.vehicle && l.vehicle.enginePower != null) {
            powerKw = parseInt(l.vehicle.enginePower);
        } else if (l.vehicleDetails) {
            for (const d of l.vehicleDetails) {
                if (d.data) {
                    const m = d.data.match(/(\d+)\s*kW/);
                    if (m) { powerKw = parseInt(m[1]); break; }
                }
            }
        }

        return {
            listing_id: l.id,
            url: url,
            make: 'Volvo',
            type: l.vehicle && l.vehicle.model || null,
            model: l.vehicle && l.vehicle.model || null,
            year: year,
            mileage_km: mileage,
            price_eur: price,
            fuel_type: l.vehicle && l.vehicle.fuel || null,
            transmission: l.vehicle && l.vehicle.transmission || null,
            body_type: null,
            title: title,
            description: l.vehicle && l.vehicle.subtitle || null,
            location: location,
            seller_type: sellerType,
            power_kw: powerKw,
        };
    });

    return { listings, numberOfPages: pp.numberOfPages || 1 };
})()
"""


def scrape_with_chrome(
    navigate_fn,
    js_fn,
    models: list[str] | None = None,
    year_from: int | None = None,
    price_to: int | None = None,
    km_to: int | None = None,
) -> list[dict]:
    """
    Scrape AutoScout24 using Chrome browser functions.

    Args:
        navigate_fn: callable(url) -> None  — navigates the browser tab
        js_fn: callable(js) -> result       — evaluates JS in the tab
        models: list of model slugs, e.g. ["v70", "xc70"]. Defaults to DEFAULT_MODELS.
        year_from: minimum registration year. Defaults to DEFAULT_YEAR_FROM.
        price_to: max price in EUR. Defaults to DEFAULT_PRICE_TO.
        km_to: max mileage in km. Defaults to DEFAULT_KM_TO.

    Returns list of listing dicts ready for upsert_listing().
    """
    models = [m.lower() for m in models] if models else DEFAULT_MODELS
    year_from = year_from or DEFAULT_YEAR_FROM
    price_to = price_to or DEFAULT_PRICE_TO
    km_to = km_to or DEFAULT_KM_TO

    search_params = (
        f"atype=C&cy=NL&damaged_listing=exclude&fregfrom={year_from}"
        f"&fuel=B&kmto={km_to}&priceto={price_to}&sort=price&ustate=N%2CU"
    )

    all_listings = []

    for model in models:
        print(f"  [autoscout] Scraping {model.upper()}...")
        page_num = 1

        while True:
            url = f"{BASE_URL}/lst/volvo/{model}?{search_params}&page={page_num}"
            navigate_fn(url)
            time.sleep(1.5)

            result = js_fn(EXTRACT_JS)
            if not result or not result.get("listings"):
                print(f"    page {page_num}: no listings, stopping")
                break

            page_listings = result["listings"]
            num_pages = result.get("numberOfPages", 1)

            for listing in page_listings:
                # Skip diesel listings (promoted results ignore fuel filter)
                fuel = listing.get("fuel_type")
                url = listing.get("url") or ""
                if fuel is not None and fuel != "Benzine":
                    continue
                if fuel is None and "-diesel-" in url:
                    continue
                listing["site"] = "autoscout24"
                all_listings.append(listing)

            print(f"    page {page_num}/{num_pages}: {len(page_listings)} listings")
            page_num += 1

            if page_num > num_pages or page_num > 20:
                break

    return all_listings
