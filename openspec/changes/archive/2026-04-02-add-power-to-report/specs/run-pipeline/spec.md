## ADDED Requirements

### Requirement: listings table includes power_kw column
The `listings` table SHALL have a `power_kw INTEGER` column. `init_db()` SHALL create it on fresh databases and add it to existing databases if absent.

#### Scenario: Fresh database includes power_kw
- **WHEN** `init_db()` is called on a new database
- **THEN** the `listings` table SHALL include a `power_kw` column of type INTEGER

#### Scenario: Existing database migrated non-destructively
- **WHEN** `init_db()` is called on a database that lacks the `power_kw` column
- **THEN** the column SHALL be added with NULL as the default for existing rows

### Requirement: upsert_listing persists power_kw
`upsert_listing()` SHALL include `power_kw` in both INSERT and ON CONFLICT UPDATE clauses.

#### Scenario: power_kw saved on insert
- **WHEN** a listing dict with `power_kw=125` is upserted
- **THEN** the stored row SHALL have `power_kw = 125`

#### Scenario: power_kw updated on re-scrape
- **WHEN** a listing is upserted a second time with a different `power_kw`
- **THEN** the stored value SHALL reflect the latest scrape
