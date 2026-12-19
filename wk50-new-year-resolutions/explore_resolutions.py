"""explore_<name>.py: wkNN Stage 2 findings lock. drop/ CSVs -> <table>.csv + headline.json
Copy to wkNN/explore_<name>.py. Comments only: you write the code. Replace each ___ and each <name>.
Rules that held in wk48:
  - Targets are written by hand, as a comment, BEFORE the assert. They come from a printed table, never memory.
  - Rates and ratios stay unrounded until display and hand-off. Pooled rates sum counts first, divide after.
  - A print() you add to read a number is temporary. Delete it once the target is written.
  - An assert message names what moved.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
import pandas as pd
import json
from stage_helpers import write_atomic, load_tables, lock, write_handoff

# 0. Config
# Paths: one constant per input file, plus OUT (~/TableauData/<name>).
# EXPECTED_<FILE>: row counts from the Stage 0 or Stage 1 printout, one constant per file.
# DUP_<KEY>_IDS: the exact set of known duplicate keys (a set, so the assert checks which ones, not just how many).
# ORPHAN_<KEY>_IDS: the exact set of keys that exist in one file and not the other.
# EXPECTED_<TOTAL>: any total the later sections add back to (all rows, all deaths, window rows, window deaths).
# Comment each constant with where it came from (which printout, which doc).

DROP = Path(__file__).parent / "drop"
OUT = Path.home() / "TableauData" / "wk50-new-year-resolutions"
EXPECTED_ROWS = {"New_Year_Resolutions_clean": 5002}   # clean.py log: 5002 rows in, 5002 rows out
EXPECTED_DAYS = 13                                   # distinct dates in the cleaning log

# 1. Load once
# Read every file one time here. Later sections use these frames, never re-read.
# Name them df_<file>.
tables = load_tables(DROP, EXPECTED_ROWS)
df = tables["New_Year_Resolutions_clean"]
df["tweet_date"] = pd.to_datetime(df["tweet_date"])

# 2. Shape asserts (the file is what we think it is)
# Row counts against EXPECTED_*.
# Keys unique, or the known exceptions named: assert the duplicated COUNT and the duplicated SET.
# Keys match across files: assert the exact orphan set, not "no orphans".
# Nulls: assert 0 on every ID column. Where nulls are expected (a measure column), assert the exact count.
#   Never assert on the whole frame: most frames have nulls somewhere.
# Unit of analysis: write one comment line ("one row is one ___"), then assert .duplicated(subset=[...]).sum() == 0
#   on the key that defines it. If a key repeats across years or groups, the key includes that column.
# A total you rely on later (all deaths, all rows): assert it against EXPECTED_*.
lock("distinct days", df["tweet_date"].nunique(), EXPECTED_DAYS)
lock("row_id unique", df["row_id"].is_unique, True)
lock("category nulls", int(df["resolution_category"].isna().sum()), 0)
# 9 of 13 days have nulls; count from the printout above, nulls follow the date, not the tweet
lock("retweet nulls", int(df["retweet_count"].isna().sum()), 1866)

# 3. Look
# Build the working tables the findings need: filters (the window), derived columns (decade), flags.
# Assert the tables add back to the source: inside + outside == total, for rows and for the measure.
# Assert the window against its own constants.
# Joins: how="left", validate="many_to_one", then assert the row count did not change and no NaN in the joined column.
daily = df.groupby("tweet_date").size()
# hand target, from the printed table: daily tweet counts, Dec 21 to Jan 2
DAILY_TARGET = [23, 70, 107, 71, 59, 142, 237, 256, 478, 383, 1529, 1272, 375]
lock("daily counts", daily.tolist(), DAILY_TARGET)
lock("daily add back", int(daily.sum()), 5002)

NYE = ["2014-12-31", "2015-01-01"]
peak = int(daily.loc[NYE].sum())
# hand target: Dec 31 + Jan 1 from the table above, added by hand: 2801
lock("peak two days", peak, 2801)
# hand target: peak / 5002 by hand, about ___
lock("peak share", peak / 5002, .56, tol=0.005)

# 4. Findings
# One sub-section per finding: 4a, 4b, ...
# Pattern: groupby/agg with named aggregation -> rate = measure / n * 1000 (unrounded) -> pivot -> ratio.
# Ranking: pick the tie rule on purpose (dense rank here). Assert the rank-1 rows are unique if the viz needs one.
# Choose the unit the finding is about (a peak-year, not an expedition, if the data splits one event over records).
# Write the hand targets as a comment above the code, from a printed table.
# Add-back assert: a rate table must sum back to the decade/group table it came from.
df["is_humor"] = df["resolution_category"] == "Humor"
by_gender = df.groupby("gender").agg(n=("is_humor", "size"), humor=("is_humor", "sum"))
by_gender["rate"] = by_gender["humor"] / by_gender["n"]

# hand targets, from the printed table
# tweets by gender: female 2490, male 2512
lock("female n", int(by_gender.loc["female", "n"]), 2490)
lock("male n", int(by_gender.loc["male", "n"]), 2512)
lock("gender add back", int(by_gender["n"].sum()), 5002)
# humor tweets: female 369, male 640
lock("female humor", int(by_gender.loc["female", "humor"]), 369)
lock("male humor", int(by_gender.loc["male", "humor"]), 640)

# hand targets: divide your two typed counts yourself.
# female rate 0.148193, male rate 0.254777, gap in points 10.6584, ratio 1.709
lock("female humor rate", by_gender.loc["female", "rate"], 0.148193, tol=0.0005)
lock("male humor rate", by_gender.loc["male", "rate"], 0.254777, tol=0.0005)
lock("gap, points", (by_gender.loc["male", "rate"] - by_gender.loc["female", "rate"]) * 100, 10.6584, tol=0.05)
lock("ratio", by_gender.loc["male", "rate"] / by_gender.loc["female", "rate"], 1.709, tol=0.05)


# 5. Lock
# One assert per number the viz will state. Comment with the hand target above each assert.
# Lists: .round(1).tolist() == [...]. Counts: exact. Message names what moved.
# Every number in the caption, title, cards and beats needs a line here. If it is not asserted, it is not stated.
# Sensitivity: drop the shaky part (one event, one row, small n) and recompute.
#   Write the by-hand target, then the RULE as a comment: the floor the headline needs, and one line of why.
#   Assert the recomputed value against the target, and against the floor. State which rows you dropped.
no_rt = df[~df["is_rt"]]
nort = no_rt.groupby("gender").agg(n=("is_humor", "size"), humor=("is_humor", "sum"))
nort["rate"] = nort["humor"] / nort["n"]

# hand target: retweet rows dropped, from the cleaning log: 635
lock("rt rows dropped", int(df["is_rt"].sum()), 635)
# hand target: rows left, 5002 minus the dropped rows: 4367
lock("rows without rt", len(no_rt), 4367)
# hand targets, from the printed table: female rate .140852, male rate .252915, ratio 1.796
lock("female rate, no rt", nort.loc["female", "rate"], .140852, tol=0.0005)
lock("male rate, no rt", nort.loc["male", "rate"], .252915, tol=0.0005)
ratio_nort = nort.loc["male", "rate"] / nort.loc["female", "rate"]
lock("ratio, no rt", ratio_nort, 1.796, tol=0.05)

# RULE: the headline "men joke about 1.7 times as often" holds only if the ratio stays at or above 1.65.
# Why: Below 1.65 the one-decimal figure becomes 1.6, and the post says 1.7. (one line)
FLOOR = 1.65
assert ratio_nort >= FLOOR, f"ratio without retweets {ratio_nort:.3f} fell below the floor {FLOOR}"

# 6. Hand-off
# OUT.mkdir(parents=True, exist_ok=True)
# One frame per file Stage 3 reads. Build with .join on the shared index or .merge(validate="one_to_one").
#   Assert row count and the column list of each.
# headline = {...}: every number the title, cards and caption will quote.
#   JSON cannot hold numpy numbers: float(...), int(...), .tolist().
#   Round here, to the precision the viz shows.
# Assert each headline value against the TYPED hand target, not against the expression that built it.
# write_atomic each file (check its signature in stage_helpers.py).
# Read back: reload each CSV and headline.json, assert row counts, column lists, and headline == the dict you wrote.

daily_out = daily.reset_index(name="tweets")
humor_out = by_gender.reset_index()
lock("daily rows", len(daily_out), 13)
lock("daily columns", list(daily_out.columns), ["tweet_date", "tweets"])
lock("humor rows", len(humor_out), 2)
lock("humor columns", list(humor_out.columns), ['gender', 'n', 'humor', 'rate'])

headline = {
    "rows": int(len(df)),
    "days": int(len(daily)),
    "peak_two_days": peak,
    "peak_share_pct": float(round(peak / 5002 * 100, 0)),
    "humor_male_pct": float(round(by_gender.loc["male", "rate"] * 100, 1)),
    "humor_female_pct": float(round(by_gender.loc["female", "rate"] * 100, 1)),
    "humor_gap_points": float(round((by_gender.loc["male", "rate"] - by_gender.loc["female", "rate"]) * 100, 1)),
    "humor_ratio": float(round(by_gender.loc["male", "rate"] / by_gender.loc["female", "rate"], 1)),
}

# hand targets, from the locked sections above
lock("headline rows", headline["rows"], 5002)
lock("headline days", headline["days"], 13)
lock("headline peak", headline["peak_two_days"], 2801)
lock("headline peak %", headline["peak_share_pct"], 56.0)
lock("headline male %", headline["humor_male_pct"], 25.5)
lock("headline female %", headline["humor_female_pct"], 14.8)
lock("headline gap", headline["humor_gap_points"], 10.7)
lock("headline ratio", headline["humor_ratio"], 1.7)

write_handoff(OUT, {"daily": daily_out, "humor_by_gender": humor_out}, headline)