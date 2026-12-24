"""explore_christmas.py: wk51 Stage 2 findings lock. raw/ xlsx -> gifts.csv + headline.json

Sections 0 to 2, 4 and 6 are complete. You fill sections 3 and 5: replace each ___ .
After each section you fill, tell Claude and answer one quiz question before the next.
Run from this folder, venv active:  python3 explore_christmas.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
import pandas as pd
from stage_helpers import lock, write_handoff

# 0. Config -----------------------------------------------------------------
SOURCE = Path(__file__).parent / "raw" / "twelve_days_of_christmas.xlsx"
OUT = Path.home() / "TableauData" / "christmas"
EXPECTED_ROWS = 12                  # one row per day of the song
EXPECTED_ONE_SET = 52983.24         # PNC 2026 total, checked against pnc.com 2026-12-23
GROUP = {1: "birds", 2: "birds", 3: "birds", 4: "birds", 5: "rings", 6: "birds",
         7: "birds", 8: "performers", 9: "performers", 10: "performers",
         11: "performers", 12: "performers"}

# 1. Load once --------------------------------------------------------------
df = pd.read_excel(SOURCE, sheet_name="Sheet1")
df = df.rename(columns={"Day": "day", "Gift Received": "gift", "2026 Estimated Value": "value"})

# 2. Shape asserts: one row is one gift -------------------------------------
assert list(df.columns) == ["day", "gift", "value"], f"columns moved: {list(df.columns)}"
assert len(df) == EXPECTED_ROWS, f"{len(df)} rows, expected {EXPECTED_ROWS}"
assert df.day.tolist() == list(range(1, 13)), f"days moved: {df.day.tolist()}"
assert df.notna().all().all(), "a blank cell in the source"
assert round(df.value.sum(), 2) == EXPECTED_ONE_SET, f"one set = {df.value.sum():.2f}"

# 3. Findings (YOURS) -------------------------------------------------------
# 3a. A gift first appears on its day and repeats every day after, through day 12.
df["times_sung"] = df["day"].max() - df["day"] + 1
# 3b. How many items arrive over the whole song? (day N brings N items each time)
df["items"] = df["day"] * df["times_sung"]
# 3c. What each gift costs over the whole song. `value` is the price of ONE appearance.
df["whole_song"] = df["value"] * df["times_sung"]
# 3d. Each gift's share of the whole song, unrounded. The skirt stripes use this.
df["share"] = df["whole_song"] / df["whole_song"].sum()
# 3e. Whole-song dollars by group. Use GROUP to add the column, then total it.
df["group"] = df["day"].map(GROUP)
by_group = df.groupby("group")["whole_song"].sum()

# 4. Add-back asserts -------------------------------------------------------
assert abs(df.share.sum() - 1) < 1e-9, f"shares add to {df.share.sum()}"
assert abs(by_group.sum() - df.whole_song.sum()) < 0.005, "groups do not add back"

# 5. Lock (YOURS) -----------------------------------------------------------
# Replace each None with a target you type BEFORE running. None fails loud.
top = df.loc[df.whole_song.idxmax()]
headline = {
    "one_set": lock("one_set", round(float(df.value.sum()), 2), EXPECTED_ONE_SET, tol=0.005),
    "whole_song": lock("whole_song", round(float(df.whole_song.sum()), 2), 223602.76, tol=0.005),
    "items": lock("items", int(df["items"].sum()), 364),
    "birds": lock("birds", round(float(by_group["birds"]), 2), 109246.8, tol=0.005),
    "performers": lock("performers", round(float(by_group["performers"]), 2), 101156.76, tol=0.005),
    "rings": lock("rings", round(float(by_group["rings"]), 2), 13199.2, tol=0.005),
    "top_gift": lock("top_gift", str(top.gift), "Seven swans a-swimming"),
    "top_share_pct": lock("top_share_pct", round(float(top.share) * 100, 1), 35.9, tol=0.05),
}
# The title says the birds win. Make the script stop if that ever stops being true.
assert by_group["performers"] < by_group["birds"] > by_group["rings"], "title no longer true: birds do not lead"

# 6. Hand-off ---------------------------------------------------------------
cols = ["day", "gift", "group", "value", "times_sung", "items", "whole_song", "share"]
write_handoff(OUT, {"gifts": df[cols]}, headline)
print("locked:", headline)
print("written to", OUT)
