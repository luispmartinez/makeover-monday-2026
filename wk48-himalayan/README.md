# Week 48: Himalayan Climbing Expeditions
**Live dashboard:** [Himalayan](https://public.tableau.com/app/profile/luis.pablo6724/viz/Himalayan_17969602079290/Himalayan)

**Makeover Monday week 48** · data: The Himalayan Database (Elizabeth Hawley), via TidyTuesday 2020-09-22
![Screenshot of the poster](screenshots/HimalayanClimbers.png)
![Screenshot of an open decade card](screenshots/HimalayanCard.png)
## The idea
Nepal, 1970 to 2019. Deaths per 1,000 member-attempts, hired staff against every other climber.
In the 1970s hired staff died at 169.1 per 1,000 attempts and other climbers at 28.8, a ratio of 5.9×.
By the 2010s the rates were 9.0 and 8.7, a ratio of 1.0×. The gap closed.
Deaths per year stayed flat, near 15 to 25, while member-attempts grew about 7×.
Click a year to see its decade's card. Click a ridge to open that decade. Click the X to close.
## How it's built
raw CSVs → clean_himalayan.py → explore_himalayan.py → build_himalayan_canvas.py → canvas CSV → Tableau

1. `build_himalayan_canvas.py` writes `himalayan_canvas.csv`, one row per polygon vertex. Tableau draws the geometry.
2. Tableau: one calculation for the shape, GEOM = MAKEPOINT(lat,lon). Mark type Polygon, Point Order on Path, Poly Id on Detail, Color on Color, sorted by Z (Minimum, ascending).
3. Interaction: `p.Selected` (a decade) and `p.Year` (a year) are string parameters. Two Change Parameter actions set them from the `Click` column. A `Show` calculation keeps rows whose `When` is `always`, `selected` (matches the decade), `year` (matches the year) or `idle` (nothing selected).
4. The color map: 174 hexes, one per draw-order level. Tableau ignores worksheet-level maps unless a palette is assigned, so the palette (`himalayan_palette.tps`) is merged into `Preferences.tps` and assigned in Edit Colors.
   On every save Tableau rewrites each `<map to=>` by position, so after saving I reset every `to` to its own hex.
5. Page background: `#2A2F6B` on both the dashboard and the sheet. Without it, Tableau Public shows hairline seams between the stacked sky bands.
## Numbers
| Metric | Value |
|---|---|
| Canvas | 1000 x 1800 |
| CSV rows | 134,833 |
| Shapes | 4,686 |
| Colors | 174 |
| Click | about 0.75 s (10 clicks, desktop, measured at 130,598 rows) |
## What I learned
- Worksheet colour maps are ignored without a palette. Tableau reassigns the to colours by position on every save, so a small script resets them.
- Hairlines on Tableau Public came from anti-aliasing between stacked bands. The fix was a matching background colour.
- Each headline font weight needs its own widths, so measuring with one font and drawing with another makes letters collide.
## Files
- `clean_himalayan.py` ... reads the TidyTuesday CSVs from `raw/`, cleans them.
- `explore_himalayan.py` ... computes the death rates, ratios and headline numbers.
- `build_himalayan_canvas.py` ... writes `himalayan_canvas.csv` and `himalayan_palette.tps` to `~/TableauData/himalayan/`.
- `screenshots/` ... the dashboard previews used above.
- `raw/` ... not committed. Download the Himalayan expeditions, members and peaks CSVs from https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-09-22 (TidyTuesday 2020-09-22), credit The Himalayan Database.
