# Week 50: New Year's Resolutions
**Live dashboard:** [Resolutions](https://public.tableau.com/app/profile/luis.pablo6724/viz/NewYearsResolutions56cameintwodays/Resolutions)

**Makeover Monday week 50** · data: https://www.kaggle.com/datasets/andrewmvd/new-years-resolutions/data (Kaggle, andrewmvd), via Makeover Monday https://makeovermonday.vercel.app/dataset/new-year-s-resolution
![Screenshot of poster](screenshots/Resolutions.png)
![Screenshot of humor](screenshots/ResolutionsHumor.png)
## The idea
2,801 of 5,002 tweets landed on two days. December 31 and January 1.
Men joke 1.7 times as often. 25.5% of men's tweets and 14.8% of women's are labelled Humor.
Click the arrow to scroll through data posts and reactions.
## How it's built
raw CSV → clean.py → explore_resolutions.py → build_resolutions_canvas.py → canvas CSV → Tableau
1. `explore_resolutions.py` writes the `daily.csv`, `humor_by_gender.csv`, and `headline.json`.
2. `build_resolutions_canvas.py` writes `resolutions_canvas.csv` - 136,497 rows. Tableau draws the geometry.
3. Tableau: GEOM = MAKEPOINT(lat,lon). Polygon mark, Point Order on Path, poly_id on Detail, Color sorted by Z.
4. Interaction: `p.Step` is an integer parameter. One Change Parameter action reads `Step Target` which the `click` value. A `Show` calc keeps rows where `[step]` = `p.Step`.
5. Color map: 112 hexes. Palette merged first, then `fix` after the first save.
6. Page background `#4A3008` on the dashboard and the sheet.
## Numbers
| Metric | Value |
|---|---|
| Canvas | 1000px X 1500px |
| CSV rows | 136,497 |
| Steps | 7 |
| Colors | 112 |
| Click | about 1.1 s (7 clicks, Chrome on desktop, measured at 136,497 rows) |
## What I learned
- Fail loud asserts stopped bad rows before they reach Tableau.
- Rebuilding the workbook took 10.5 minutes, down from 28.
## Files
- `clean.py` ... reads the Makeover Monday CSV from `raw/`, cleans it.
- `explore_resolutions.py` ... computes the resolutions by day, humor ratios by female and male and headline numbers.
- `build_resolutions_canvas.py` ... writes `resolutions_canvas.csv` and `resolutions_palette.tps` and `resolutions_color_map.xml` to `~/TableauData/wk50-new-year-resolutions/`.
- `screenshots/` ... the dashboard previews used above.
- `raw/` ... not committed. Download the resolutions CSV from Makeover Monday https://makeovermonday.vercel.app/dataset/new-year-s-resolution