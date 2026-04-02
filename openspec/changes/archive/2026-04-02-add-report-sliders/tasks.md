## 1. Data ranges

- [x] 1.1 In `generate_report()`, compute per-column min/max across all listings: year, price_eur, mileage_km, ratio (price/mileage), power_kw, distance (from location cache)
- [x] 1.2 Pass the computed ranges into the HTML template as embedded JS variables

## 2. Slider CSS

- [x] 2.1 Add CSS for the dual-handle slider wrapper, track, filled range, and both `<input type="range">` thumbs (overlay technique)
- [x] 2.2 Add CSS for slider label and current value display (e.g. "€3,450 – €15,000")

## 3. Slider JS component

- [x] 3.1 Write `initSlider(id, min, max, fmt)` function: sets up two overlapping range inputs, syncs them to prevent crossing, updates the filled track gradient and label on every `input` event
- [x] 3.2 Initialise all six sliders from the embedded data-range variables (Year, Price, Mileage, €/km, Power, Distance)

## 4. Filter integration

- [x] 4.1 Extend `applyFilters()` to read each slider's current [min, max] and hide rows whose `data-val` for that column falls outside the range
- [x] 4.2 Wire each slider's `input` event to call `applyFilters()`

## 5. Controls layout

- [x] 5.1 Add the six slider controls to the `.controls` bar in the HTML template, each labelled with column name and showing the current range values
- [x] 5.2 Verify sliders render correctly and live count updates on interaction

## 6. Verify

- [x] 6.1 Regenerate the report and confirm all six sliders appear, initialise to full range, filter rows correctly, and work alongside the existing checkboxes
