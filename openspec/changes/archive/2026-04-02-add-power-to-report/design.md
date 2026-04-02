## Context

The scraper extracts listing data from `__NEXT_DATA__` on AutoScout24 search result pages. The exact field name for engine power is not confirmed — `vehicle.powerKw` and `vehicle.enginePower` are candidates, with a `vehicleDetails` icon scan as fallback. Power is stored as `power_kw` (integer kW) and the report derives pk from it.

## Goals / Non-Goals

**Goals:**
- Extract `power_kw` from `__NEXT_DATA__` with a multi-candidate fallback
- Persist `power_kw` in the DB
- Display as "X kW / Y pk" in a sortable report column

**Non-Goals:**
- Fetching individual listing pages to fill in missing power values
- Storing hp/pk separately in the DB (derived at display time: `pk = round(kW × 1.341)`)

## Decisions

### Field extraction order
Try in sequence: `vehicle.powerKw` → `vehicle.enginePower` → scan `vehicleDetails` for an entry whose `data` matches `\d+ kW`. Stop at first non-null result.

**Why**: Field name is unconfirmed. The fallback chain costs nothing at runtime and avoids a re-scrape if the primary candidate is wrong.

### Store kW only, derive pk in report
**Why**: kW is the authoritative SI unit; pk is display-only and trivially derived (`× 1.341`, rounded). Storing both would create a redundancy to keep in sync.

### DB migration: ADD COLUMN with default NULL
SQLite supports `ALTER TABLE listings ADD COLUMN power_kw INTEGER` non-destructively. Existing rows get NULL; next scrape fills them in.

**Why**: Avoids dropping and recreating the table, preserving existing data.

## Risks / Trade-offs

- **Field name wrong** → all `power_kw` values NULL after first scrape. Mitigation: check a handful of rows immediately after scraping; if all NULL, inspect raw `__NEXT_DATA__` and adjust field name.
- **vehicleDetails icon name unknown** → fallback may also miss. Same mitigation.
- **pk conversion is approximate** → 1 kW = 1.34102 hp; rounding to integer is sufficient for car comparison purposes.

## Open Questions

- Confirmed field name in `__NEXT_DATA__`? (Discovered on first scrape run.)
