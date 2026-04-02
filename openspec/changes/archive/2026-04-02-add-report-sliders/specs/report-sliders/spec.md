## ADDED Requirements

### Requirement: Report provides dual-handle range sliders for numeric columns
The HTML report SHALL include a dual-handle range slider for each numeric column: Year, Price, Mileage, €/km, Power, and Distance. Each slider SHALL be initialised to the full data range of that column so no rows are hidden on load.

#### Scenario: Sliders initialised to full range
- **WHEN** the report is opened in a browser
- **THEN** all sliders SHALL be set to their full min–max range and all rows SHALL be visible (subject to other active filters)

#### Scenario: Slider filters rows outside range
- **WHEN** a user adjusts a slider to narrow the range (e.g. max price to €10,000)
- **THEN** rows whose `data-val` for that column falls outside the range SHALL be hidden

#### Scenario: Sliders work alongside checkbox filters
- **WHEN** both a slider range and a checkbox filter are active
- **THEN** only rows satisfying ALL active filters SHALL be visible

#### Scenario: Live count updates on slider change
- **WHEN** a slider value changes
- **THEN** the "Showing X listings" count SHALL update immediately to reflect the new filtered set

### Requirement: Slider ranges derived from actual data
`report.py` SHALL compute the min and max value for each numeric column across all listings and embed them as the slider bounds. Sliders SHALL NOT use hardcoded ranges.

#### Scenario: Range reflects current data
- **WHEN** the report is generated from a DB with listings spanning 2011–2016
- **THEN** the Year slider bounds SHALL be 2011 and 2016

### Requirement: Report remains self-contained
The slider implementation SHALL use only inline CSS and JS. No external libraries or CDN links SHALL be added.

#### Scenario: Report works offline
- **WHEN** the report HTML file is opened without internet access
- **THEN** all sliders SHALL function correctly
