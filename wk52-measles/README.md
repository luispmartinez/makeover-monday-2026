# Week 52: Measles in the United States: Before and After the Vaccine

*MEASLES RISE? VACCINE, ITS DEMISE*

**Live dashboard:** [Measles in the United States](https://public.tableau.com/app/profile/luis.pablo6724/viz/MeaslesintheUnitedStatesBeforeandAftertheVaccine/Measles)

**Makeover Monday week 52** · data: Project Tycho and CDC, via [Our World in Data](https://ourworldindata.org/measles-vaccines-save-lives)

![One virus, one spike per year](screenshots/measles_spikes.png)
![A clicked year and the state panels](screenshots/measles_states.png)

## The idea
Each spike on the virus is a year, 1912 to 2022. Its length is the measles rate in the median state.
From 1962 to 1968 that rate fell 97%, from 200.2 to 5.4 cases per 100,000.
Click a spike to see the year's rate and a panel for each state. Click the spiral to reset.

## How it's built
measles.csv → explore_measles.py → build_measles_canvas.py → canvas CSV → Tableau

1. Python draws everything, including the text, as polygons and writes one row per vertex.
2. Tableau: GEOM = MAKEPOINT([lat], [lon]). Mark type Polygon, point_order on Path, poly_id on Detail, Color sorted by z (Minimum, ascending).
3. Interaction: `p.Year` is an integer parameter, set from the `click` column by a parameter action. A `Show` calculation keeps rows by their `when` tag: `always`, `idle`, `selected` or `lit`.
4. Colors: `colour_step.py merge` adds the palette before it is assigned in Tableau, and `colour_step.py fix` repairs the color map after saving.

## Numbers
| Metric | Value |
|---|---|
| Canvas | 1000 x 1340 |
| CSV rows | 198,183 |
| Colors | 22 |
| First image | about 3.4 s |
| Click | about 1.6 s median (15 clicks, range 1.2 to 1.9 s) |

## What I learned
- With one click, I can show multiple new views; card for year and case rate and trellis of state rates.
- One parameter can switch the whole page from light to dark: both views are rows in the same file.

## Files
- `explore_measles.py` ... locks the headline numbers.
- `build_measles_canvas.py` ... draws the virus, vaccine and state panels and writes the canvas CSV and palette.
- `screenshots/` ... the images above.
- `raw/` ... not committed. Holds the source data.
