# Week 51: The 12 Days of Christmas: What the Song Costs

*Let us go, carol by carol, and count the cost of love.*

**Live dashboard:** [The 12 Days of Christmas](https://public.tableau.com/app/profile/luis.pablo6724/viz/The12DaysofChristmasWhattheSongCosts/12DaysofChristmas)

**Makeover Monday week 51** · data: [PNC Christmas Price Index](https://www.pnc.com/en/about-pnc/topics/pnc-christmas-price-index.html) 2026, via Makeover Monday

![The postcard](screenshots/12DaysofChristmas.png)
![An open gift box](screenshots/12DaysofChristmasSwans.png)

## The idea
Sing the whole song and you give 364 gifts, at $223,603 in 2026 prices.
The 42 swans cost $80,325, 35.9% of the total. The birds together cost $109,247.
The caroler's skirt shows each gift's share of the cost. Click a gift box to open it, and click the card to close it.

## How it's built
raw xlsx → explore_christmas.py → build_christmas_canvas.py + christmas_art.py → canvas CSV → Tableau

1. Python draws everything, including the text, as polygons and writes one row per vertex.
2. Tableau: GEOM = MAKEPOINT([lat], [lon]). Mark type Polygon, point_order on Path, poly_id on Detail, Color sorted by z (Minimum, ascending).
3. Interaction: `p.Selected` is a string parameter, set from the `click` column by a parameter action. A `Show` calculation keeps rows that are `always`, `selected` for the chosen gift, or `closed` for every other gift.
4. Colors: `colour_step.py merge` adds the palette before it is assigned in Tableau, and `colour_step.py fix` repairs the color map after saving.

## Numbers
| Metric | Value |
|---|---|
| Canvas | 1300 x 805 |
| CSV rows | 97,266 |
| Colors | 76 |
| First load | about 4.4 s |
| Click | about 1.8 s median (17 clicks, range 1.5 to 2.1 s) |

## What I learned
- A gift box opens by swapping two sets of rows: the closed lid hides and the open lid shows.
- Tableau draws this viz on its server, so each click waits for a new image.

## Inspiration
Jennifer Dawes, "Data Art: Polygon Self Portrait".

## Files
- `explore_christmas.py` ... locks the headline numbers.
- `christmas_art.py` ... draws the caroler, gift boxes and background.
- `build_christmas_canvas.py` ... lays out the dashboard and writes the canvas CSV and palette.
- `screenshots/` ... the images above.
- `raw/` ... not committed. Holds the source spreadsheet.
