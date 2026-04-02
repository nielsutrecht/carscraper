## Why

Engine power (kW / pk) is a key factor when comparing cars but is currently absent from the report. Adding it lets listings be evaluated on performance alongside price and mileage without clicking through to each one.

## What Changes

- Extract `power_kw` from AutoScout24 `__NEXT_DATA__` during scraping (`vehicle.powerKw` → `vehicle.enginePower` → `vehicleDetails` iconName fallback)
- Store `power_kw` (integer, nullable) as a new column in the `listings` table
- Display power in the HTML report as "125 kW / 170 pk" with a sortable column

## Capabilities

### New Capabilities

<!-- None — no new capabilities introduced -->

### Modified Capabilities

- `autoscout24-scraper`: Extraction now includes `power_kw` field
- `run-pipeline`: DB schema gains a `power_kw` column on `listings`

## Impact

- Modified: `scrapers/autoscout.py` — add power extraction to `EXTRACT_JS`
- Modified: `db.py` — add `power_kw INTEGER` column to `listings` schema and upsert
- Modified: `report.py` — add Power column, format as "X kW / Y pk"
