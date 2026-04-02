# Scrape skill

Run a configurable car scrape based on the user's request, then generate an updated HTML report.

## Trigger phrases

- "scrape volvo v70,v90"
- "scrape v70 2011+"
- "scrape xc70, price under 15000"
- Any request to run/start/do a scrape with model or filter overrides

## Instructions

### 1. Parse the user's request

Extract these optional parameters from the user's natural language:

| Parameter | Example input | CLI flag |
|-----------|--------------|----------|
| models | "v70,xc70", "v70 and v90", "v70" | `--models v70,xc70` |
| year_from | "2011+", "from 2012", "2010 or newer" | `--year-from 2011` |
| price_to | "under €15k", "max 12000", "≤€18,000" | `--price-to 15000` |
| km_to | "under 200k km", "max 150000 km" | `--km-to 200000` |

Model names should be lowercased slugs: `v70`, `xc70`, `v90`, `xc60`, etc.

If a parameter is not mentioned, omit its flag — the scraper uses sensible defaults (V70+XC70, 2010+, ≤€20k, ≤280k km).

### 2. Run the scrape

```bash
cd /Users/niels/src/personal/carscraper
python run.py [flags based on parsed params]
```

Example for "scrape volvo v70,v90, 2011+":
```bash
python run.py --models v70,v90 --year-from 2011
```

Run this using the Bash tool. The scraper opens a visible Chrome window and takes several minutes.
Keep the user informed: tell them what command you're running and that a browser window will open.

### 3. Generate the report

After the scrape completes, run:
```bash
cd /Users/niels/src/personal/carscraper && python report.py
```

Then tell the user the report has been saved to `report.html`.

## Notes

- The scraper uses Playwright (headless=False) so a Chrome window will open and navigate automatically.
- Each model × site combination is scraped page by page — this takes a few minutes total.
- Results are upserted into `carscrape.db` — re-running with the same params refreshes existing listings.
