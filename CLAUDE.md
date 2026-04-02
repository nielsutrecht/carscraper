# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

A Python project that scrapes car listing sites to help find a Volvo V70 or XC70. Results are stored in a local SQLite database and can be exported as HTML reports.

## Search Filters

- **Models**: Volvo V70, Volvo XC70
- **Year**: 2010 or newer
- **Fuel**: Gasoline only (no diesel)
- **Max price**: €20,000
- **Max mileage**: 280,000 km

## Target Sites

- **AutoScout24 NL**: https://www.autoscout24.nl/
- **Marktplaats** (cars section): https://www.marktplaats.nl/c/auto-s/
- **Gaspedaal** (future): https://www.gaspedaal.nl/

## Architecture

```
carscrape/
├── db.py              # SQLite schema, upsert logic, snapshot model
├── scrapers/
│   ├── autoscout.py   # AutoScout24 scraper
│   └── marktplaats.py # Marktplaats scraper
├── report.py          # HTML report generation from DB
├── run.py             # Entry point: runs all scrapers, saves to DB
└── carscrape.db       # SQLite database (gitignored)
```

## Running

```bash
# Run all scrapers and update the database
python run.py

# Generate HTML report from current DB state
python report.py
```

## Database Model

Each listing is stored as a **latest-snapshot-only** record, keyed by `(site, listing_id)`. Re-running the scraper upserts rows — no history is kept. Fields to capture per listing:

- `site`, `listing_id`, `url`
- `make`, `model`, `year`, `mileage_km`, `price_eur`
- `fuel_type`, `transmission`, `body_type`
- `title`, `description` (if available)
- `location`, `seller_type` (dealer/private)
- `scraped_at` (timestamp of last update)

## Browser Automation

Use the `mcp__claude-in-chrome__*` tools for scraping — drive the actual browser to handle JS-rendered pages. Always call `mcp__claude-in-chrome__tabs_context_mcp` first to get tab context before creating new tabs.

## HTML Report

The report should be a single self-contained HTML file listing all current results, sortable by price and mileage, with links to the original listings.
