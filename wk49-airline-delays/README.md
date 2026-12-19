# Week 49: Airlines Cancellation US Grounded
**Live dashboard:** [Airline_Cancellations](https://public.tableau.com/app/profile/luis.pablo6724/viz/AirlinesCancelled_17972686264260/AirlinesCancelled)

**Makeover Monday week 49** · data: Flightaware (https://www.flightaware.com/miserymap/), via Makeover Monday 2026-12-07
![Screenshot of the poster](screenshots/AirlinesCancelledTower.png)
![Screenshot of an open day card](screenshots/AirlinesCancelledCard.png)
## The idea
Friday, November 13, 2026, 9,938 cancelled flights worldwide. 93% of cancelled flights touched the US.
11 times higher than November 11, 2026.
By Saturday, November 14, 2026, 2,860 flights remained cancelled.
Click a date to see the top five cancelled origin and destination airports card.
## How it's built
raw CSVs → clean_airlines.py → explore_airlines.py → build_airlines_canvas.py → canvas CSV → Tableau

1. `build_airlines_canvas.py` writes `airlines_canvas.csv`, one row per polygon vertex. Tableau draws the geometry.
2. Tableau: one calculation for the shape, GEOM = MAKEPOINT(lat,lon). Mark type Polygon, Point Order on Path, Poly Id on Detail, Color on Color, sorted by Z (Minimum, ascending).
3. Interaction: `p.Selected` (a day) is a string parameter. One Change Parameter action sets it from the `Click` column. A `Show` calculation keeps rows whose `When` is `always`, `selected` and `place`(matches the day), or `idle` (nothing selected).
4. The color map: 106 hexes, one per draw-order level. Tableau ignores worksheet-level maps unless a palette is assigned, so the palette (`airlines_palette.tps`) is merged into `Preferences.tps` and assigned in Edit Colors.
   On the first save Tableau rewrites each `<map to=>` by position, so after saving I reset every `to` to its own hex.
5. Page background: `#2A3566` on both the dashboard and the sheet.
## Numbers
| Metric | Value |
|---|---|
| Canvas | 1000 x 1580 |
| CSV rows | 61,719 |
| Shapes | 2,003 |
| Colors | 106 |
| Click | about 1.1 s (9 clicks, desktop, measured at 61,719 rows) |
## What I learned
- The build was fast. About 30 minutes of Tableau work. The setup: one canvas CSV with Show and Click columns, a palette merged ahead of time, and a script that fixes the colour map.
- Colour assignment. Plan for the reshuffle: merge the palette first, sort Color by Z, then run the fix.

## Files
- `clean_airlines.py` ... reads the Makeover Monday CSV from `raw/`, cleans them.
- `explore_airlines.py` ... computes the cancelled flights by day, ratios and headline numbers.
- `build_airlines_canvas.py` ... writes `airlines_canvas.csv` and `airlines_palette.tps` to `~/TableauData/wk49-airline-delays/`.
- `screenshots/` ... the dashboard previews used above.
- `raw/` ... not committed. Download the airline cancellations CSV from Makeover Monday https://makeovermonday.vercel.app/dataset/airline-delays-and-cancellations-during-the-u-s-grounding
