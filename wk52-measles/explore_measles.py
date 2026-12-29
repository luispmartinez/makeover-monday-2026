"""explore_measles.py: wk52 Stage 2 findings lock. raw/measles.csv -> years.csv, wall.csv, headline.json

Sections 0 to 2, 4 and 6 are complete. You fill sections 3 and 5.
3: replace each ___ .   5: replace each None with a target you type BEFORE running.
After each section you fill, tell Claude and answer one quiz question before the next.
Run from this folder, venv active:  python3 explore_measles.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
import pandas as pd
from stage_helpers import lock, write_handoff

# 0. Config -----------------------------------------------------------------
SOURCE = Path(__file__).parent / "raw" / "measles.csv"
OUT = Path.home() / "TableauData" / "wk52-measles"     # same folder Stage 3 and colour_step.py use
EXPECTED_ROWS = 6103
FIRST_YEAR, LAST_YEAR = 1912, 2022       # before 1912 the reporting is thin
VACCINE_YEAR = 1963
NOT_STATES = {"District of Columbia", "American Samoa", "Guam", "Northern Mariana Islands",
              "Puerto Rico", "Virgin Islands, U.S."}

# 1. Load once --------------------------------------------------------------
df = pd.read_csv(SOURCE).rename(columns={"country": "state"})     # the "country" column holds states

# 2. Shape asserts: one row is one state in one year ------------------------
assert list(df.columns) == ["state", "year", "case_count", "source", "case_rate"], f"columns moved: {list(df.columns)}"
assert len(df) == EXPECTED_ROWS, f"{len(df)} rows, expected {EXPECTED_ROWS}"
assert df.duplicated(subset=["state", "year"]).sum() == 0, "a state-year repeats"
assert df[["state", "year", "case_count"]].notna().all().all(), "a blank in a key or count column"
assert NOT_STATES <= set(df.state), f"not in the file: {NOT_STATES - set(df.state)}"

# 3. Findings (YOURS) -------------------------------------------------------
# 3a. Keep the 50 states, FIRST_YEAR to LAST_YEAR (both ends included).
states = df[~df.state.isin(NOT_STATES) & (df.year.between(FIRST_YEAR,LAST_YEAR))].copy()
# 3b. One row per year: the median state's rate, and how many states had a rate. Columns: year, median_rate, n_states.
years = states.groupby("year").agg(median_rate=("case_rate", "median"), n_states=("case_rate", "count")).reset_index()
med = years.set_index("year").median_rate
# 3c. The single worst state-year (the whole row).
peak = states.loc[states.case_rate.idxmax()]
# 3d. How far the median state fell from 1962 to 1968, as a share (0 to 1).
drop = (med[1962] - med[1968]) / med[1962]
# 3e. The wall: one row per state-year that HAS a rate. A blank is not a zero. Columns: state, year, case_rate.
wall = states.dropna(subset =["case_rate"])[["state", "year", "case_rate"]]

# 4. Add-back asserts -------------------------------------------------------
assert states.state.nunique() == 50, f"{states.state.nunique()} states"
assert years.year.tolist() == list(range(FIRST_YEAR, LAST_YEAR + 1)), "a year is missing"
assert len(wall) == years.n_states.sum(), "wall and years disagree"
assert wall.case_rate.notna().all(), "a blank got into the wall"

# 5. Lock (YOURS) -----------------------------------------------------------
# Replace each None with a target you type BEFORE running. None fails loud.
headline = {
    "med_1962": lock("med_1962", round(float(med[1962]), 1), 200.2, tol=0.05),
    "med_1968": lock("med_1968", round(float(med[1968]), 1), 5.4, tol=0.05),
    "drop_pct": lock("drop_pct", round(float(drop) * 100), 97),
    "peak_state": lock("peak_state", str(peak.state), "Utah"),
    "peak_year": lock("peak_year", int(peak.year), 1942),
    "peak_rate": lock("peak_rate", round(float(peak.case_rate), 1), 3399.6, tol=0.05),
    "peak_one_in": lock("peak_one_in", round(100_000 / float(peak.case_rate)), 29),
    "peak_median_year": lock("peak_median_year", int(med.idxmax()), 1935),
    "peak_median": lock("peak_median", round(float(med.max()), 1), 571.9, tol=0.05),
}
# The story is a collapse. Stop if that ever stops being true.
assert med.loc[1968:].max() < med.loc[FIRST_YEAR:VACCINE_YEAR - 1].median(), "no collapse after the vaccine"

# 6. Hand-off ---------------------------------------------------------------
write_handoff(OUT, {"years": years, "wall": wall}, headline)
print("locked:", headline)
print("written to", OUT)
