## 1. Database

- [x] 1.1 Add `power_kw INTEGER` to the `CREATE TABLE` statement in `db.py`
- [x] 1.2 Add `ALTER TABLE listings ADD COLUMN power_kw INTEGER` migration in `init_db()` (no-op if column exists)
- [x] 1.3 Add `power_kw` to `upsert_listing()` INSERT and ON CONFLICT UPDATE clauses

## 2. Scraper

- [x] 2.1 Add power extraction to `EXTRACT_JS` in `autoscout.py`: try `vehicle.powerKw`, then `vehicle.enginePower`, then scan `vehicleDetails` for `\d+ kW` pattern
- [x] 2.2 Add `power_kw` to the returned listing object in `EXTRACT_JS`
- [x] 2.3 Run the scraper and verify `power_kw` is populated (check a sample in the DB); if all NULL, inspect raw `__NEXT_DATA__` and correct the field name

## 3. Report

- [x] 3.1 Add `fmt_power(kw)` helper in `report.py`: returns `"X kW / Y pk"` (pk = `round(kw * 1.341)`) or `"—"` if None
- [x] 3.2 Add Power column header to the table (`data-col` index after existing columns)
- [x] 3.3 Add `power_kw` cell to `ROW_TEMPLATE` with `data-val` for sorting
- [x] 3.4 Regenerate report and verify Power column appears and sorts correctly
