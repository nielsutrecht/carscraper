## ADDED Requirements

### Requirement: Scraper extracts engine power
The scraper SHALL extract engine power in kW from each listing. It SHALL try `vehicle.powerKw`, then `vehicle.enginePower`, then scan `vehicleDetails` for an entry whose `data` matches a kW pattern. If none yield a value, `power_kw` SHALL be `None`.

#### Scenario: Power available as vehicle.powerKw
- **WHEN** a listing has `vehicle.powerKw` set to a numeric value
- **THEN** `power_kw` SHALL be that integer value

#### Scenario: Power available as vehicle.enginePower
- **WHEN** `vehicle.powerKw` is absent but `vehicle.enginePower` is set
- **THEN** `power_kw` SHALL be the integer value of `vehicle.enginePower`

#### Scenario: Power only in vehicleDetails
- **WHEN** neither vehicle field is present but a vehicleDetails entry contains a string matching `\d+ kW`
- **THEN** `power_kw` SHALL be the integer parsed from that string

#### Scenario: Power unavailable
- **WHEN** none of the candidate fields contain power data
- **THEN** `power_kw` SHALL be `None` and the listing SHALL still be saved
