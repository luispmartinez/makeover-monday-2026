# Week 47: Probability Words
**Live dashboard:** [Probability Words](https://public.tableau.com/app/profile/luis.pablo6724/viz/ProbabilityWords/Probability)

**Makeover Monday week 47** · data: CAPphrase, Kucharski, CC-BY (TidyTuesday 2026-03-10)
![Screenshot of the head-to-head view](screenshots/ProbabilityViewA.png) 
![Screenshot of the what-people-say view](screenshots/ProbabilityViewB.png) 
![Screenshot of an open card](screenshots/ProbabilityOpenCard.png)
## The idea
5,174 people judged 19 phrases. Head-to-head view: Will Happen ranks first and
Almost No Chance last. The biggest gap between neighbors is Could Happen
(strength -0.76) to Unlikely (strength -2.76), a difference of 2.0 on the Bradley-Terry
log-strength scale. Could Happen judged more likely than Unlikely about 88% of the time.
What-people-say view (0-100%): Realistic Possibility has the widest spread. Its
median is 60%, and the middle half of answers fall between 40% and 75%, a
35-point spread.
## How it's built
raw CSVs → explore_probability.py → phrases.csv → build_probability_canvas.py → canvas CSV → Tableau

1. `build_probability_canvas.py` writes `probability_canvas.csv`, one row per polygon vertex and Tableau draws its geometry.
2. Tableau: needs one calculation: GEOM = MAKEPOINT(lat,lon). The mark type is Polygon, with Point Order on Path, Poly Id on Detail, and Color on Color. Color is sorted by Z, aggregated to MIN.  
3. The color map: 132 `<map>` entries in the `.twb`, one per hex in the CSV, each
   `to` equal to its own lowercase hex. These must NOT be in the `.twb`: `palette='NAME'` and `<color-palette>`.
   Tableau adds both when you first open the workbook or use the color dialog, sorts the hexes, and reassigns colors by position.
   Result: 20 of 132 colors matched.
4. Page background: `#130a2b` is set in `<style-rule element='table'>` of the worksheet, not in the CSV.
## Numbers
| Metric | Value |
|---|---|
| Canvas | 1000 x 1520 |
| CSV rows | 185,493 |
| Colors | 132 |
| Median click | 0.94 s (n=20, measured at 184,591 rows) |
## What I learned
Tableau handles 185k rows at about 1 s per click.
Prefer creating custom cards in Python versus custom tooltips in Tableau. Python is more flexible and aesthetically pleasing.
TitleFont steps 2→6 produce more visually pleasing letters. The row cost and click speed are negligible. Title added 7,024 rows and the median click time stayed about 0.9 s. 
## Files
- `explore_probability.py` ... reads `pairwise_comparisons.csv` and `absolute_judgements.csv` from `raw/`, fits Bradley-Terry strengths, medians, IQRs, and win rates, writes `phrases.csv` and `headline.json` to `~/TableauData/wk47-probability-words/`
- `build_probability_canvas.py` ... reads `phrases.csv`, writes `probability_canvas.csv` and `probability_palette.tps` and `probability_color_map.xml` (not committed) to `~/TableauData/wk47-probability-words/`
- `screenshots/` ... the dashboard preview used above
- `raw/` ... not committed. Download `pairwise_comparisons.csv` and `absolute_judgements.csv` from https://github.com/rfordatascience/tidytuesday/tree/main/data/2026/2026-03-10#readme (TidyTuesday 2026-03-10), credit Adam Kucharski, license CC-BY.