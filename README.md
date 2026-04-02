# carscraper

Scrapes Dutch car listing sites to find Volvo V70/XC70s. Results are stored in a local SQLite database and exported as a sortable HTML report.

**Supported sites:** AutoScout24 NL, Marktplaats

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
```

## Usage

### Run a scrape

```bash
# Default: V70 + XC70, 2010+, gasoline, ≤€20k, ≤280k km
python run.py

# Override models and/or filters
python run.py --models v70,v90 --year-from 2011
python run.py --models v70 --year-from 2012 --price-to 15000 --km-to 200000
```

| Flag | Default | Description |
|------|---------|-------------|
| `--models` | `v70,xc70` | Comma-separated model slugs |
| `--year-from` | `2010` | Minimum registration year |
| `--price-to` | `20000` | Max price (EUR) |
| `--km-to` | `280000` | Max mileage (km) |

A Chrome window opens during scraping — this is expected. Re-running upserts existing listings rather than duplicating them.

### Generate the HTML report

```bash
python report.py
```

Opens `report.html` — a self-contained file with all current listings, sortable by price and mileage, with links to the original ads.

### `/scrape` skill (Claude Code)

If you use [Claude Code](https://claude.ai/code), the project includes a `/scrape` skill. You can run scrapes using natural language:

```
/scrape v70,v90 2011+
/scrape xc70 under €15k max 200k km
```

## Database

Results are stored in `carscrape.db` (SQLite, gitignored). The schema is a single `listings` table keyed by `(site, listing_id)` — latest snapshot only, no history. A `location_cache` table stores geocoded distances to Utrecht.

## License

MIT — see [LICENSE](LICENSE).
