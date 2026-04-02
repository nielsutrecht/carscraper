## Why

The report currently only has checkbox filters for transmission and completeness. Adding min-max sliders for all numeric columns (Year, Price, Mileage, €/km, Power, Distance) lets listings be narrowed interactively without leaving the page or re-running the scraper.

## What Changes

- Add a pure inline-JS dual-handle range slider component to the HTML report (no CDN dependency)
- Add six sliders to the controls bar: Year, Price (€), Mileage (km), €/km, Power (kW), Distance (km)
- Each slider initialises to the full data range so nothing is filtered by default
- Sliders integrate with the existing `applyFilters()` function — all filters apply together

## Capabilities

### New Capabilities

- `report-sliders`: Dual-handle range sliders for numeric filtering in the HTML report

### Modified Capabilities

<!-- None — existing filter behaviour is extended, not changed -->

## Impact

- Modified: `report.py` — slider CSS, slider JS component, slider HTML controls, `applyFilters()` integration
- No changes to DB, scraper, or run pipeline
