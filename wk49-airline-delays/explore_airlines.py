"""explore_airlines.py: wk49 Stage 2 findings lock. drop/ CSVs -> airlines_stage2 CSVs + headline.json
Follows explore_template.py (sections 0 to 6).
Rules that held in wk48: targets are typed by hand BEFORE the assert, from a printed table. Rates unrounded
until display. A print() you add to read a number is temporary. An assert message names what moved.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
import pandas as pd
import json
from stage_helpers import write_atomic

# 0. Config
AGGREGATES_PATH  = Path(__file__).parent / "drop" / "aggregates.csv"
AIRLINES_PATH   = Path(__file__).parent / "drop" / "airline.csv"
DEST_PATH     = Path(__file__).parent / "drop" / "dest.csv"
ORIGIN_PATH     = Path(__file__).parent / "drop" / "origin.csv"
OUT        = Path.home() / "TableauData" / "wk49-airline-delays"

# 1. Load once:
PATHS = {
    "aggregates": AGGREGATES_PATH,
    "airline":    AIRLINES_PATH,
    "origin":     ORIGIN_PATH,
    "dest":       DEST_PATH,
}
EXPECTED_ROWS = {"aggregates": 4, "airline": 399, "origin": 400, "dest": 400}

tables = {}
for name, path in PATHS.items():
    col = "day" if name == "aggregates" else "date"
    t = pd.read_csv(path, parse_dates=[col])
    assert len(t) == EXPECTED_ROWS[name], f"{name}: rows moved: {len(t)}"
    assert pd.api.types.is_datetime64_any_dtype(t[col]), f"{name}: {col} is not a datetime"
    tables[name] = t

agg, air, orig, dest = tables["aggregates"], tables["airline"], tables["origin"], tables["dest"]
agg = agg.sort_values("day").reset_index(drop=True)
assert list(agg["day"].dt.day) == [11, 12, 13, 14]
CANCELS_ALL = [895, 1724, 9938, 2860]   # by day, Nov 11 to Nov 14
CANCELS_US  = [99, 1026, 9201, 2336]
DELAYS_ALL = [16451, 22543, 25043, 26880]
DELAYS_US = [3424, 6886, 7470, 11126]

assert agg["cancels_all"].tolist() == CANCELS_ALL, "cancels_all moved"
assert agg["cancels_us"].tolist()  == CANCELS_US, "cancels_us moved"
assert agg["delays_all"].tolist() == DELAYS_ALL, "delays_all moved"
assert agg["delays_us"].tolist()  == DELAYS_US, "delays_us moved"

assert air.duplicated(subset=["date", "airline"]).sum() == 0, "airline: date + airline not unique"  # one row is one airline on one day"
assert orig.duplicated(subset=["date", "iata"]).sum() == 0, "origin: date + iata not unique" # one row is one origin on one day"
assert dest.duplicated(subset=["date", "iata"]).sum() == 0, "destination: date + iata not unique" # one row is one destination on one day"

# 2. Shape asserts
# Nulls: the key and measure columns are complete (Stage 1 found none)
for name, df in tables.items():
    assert not df.isna().any().any(), f"{name}: nulls appeared"

# Coverage: the sheet's cancelled sum vs the day total in aggregates
sheet_air = air.groupby("date")["cancelled"].sum()
cover_air = sheet_air / agg.set_index("day")["cancels_all"]

AIR_SUMS  = [853, 1667, 9870, 2856]                       # typed from the print above
AIR_COVER = [0.953, 0.967, 0.993, 0.999]                  # rounded to 3 places
assert sheet_air.tolist() == AIR_SUMS, "airline cancelled sums moved"
assert cover_air.round(3).tolist() == AIR_COVER, "airline coverage moved"
assert (cover_air >= 0.95).all(), "airline coverage fell below the floor"   # the top 100 carriers account for most cancellations"

sheet_orig = orig.groupby("date")["cancelled"].sum()
cover_orig = sheet_orig / agg.set_index("day")["cancels_all"]
# dest: same two lines
sheet_dest = dest.groupby("date")["cancelled"].sum()
cover_dest = sheet_dest / agg.set_index("day")["cancels_all"]

ORIG_SUMS  = [569, 1223, 8327, 2168]
ORIG_COVER = [.636, .709, .838, .758]        # three places, from the print
DEST_SUMS  = [587, 1209, 8027, 2287]
DEST_COVER = [.656, .701, .808, .8]
assert sheet_orig.tolist() == ORIG_SUMS, "origin cancelled sums moved"
assert cover_orig.round(3).tolist() == ORIG_COVER, "origin coverage moved"
assert (cover_orig >= .63).all(), "origin coverage fell below the floor"   # the top 100 airports account for most cancellations"
# dest: same three
assert sheet_dest.tolist() == DEST_SUMS, "destination cancelled sums moved"
assert cover_dest.round(3).tolist() == DEST_COVER, "destination coverage moved"
assert (cover_dest >= .65).all(), "destination coverage fell below the floor"   # the top 100 airports account for most cancellations"

assert all(df.groupby("date")["cancelled"].apply(lambda s: s.is_monotonic_decreasing).all() for df in (air, orig, dest)), "sheets are no longer sorted by cancelled"

# no US carrier or airport sets

# 3. Look
days = agg[["day", "cancels_all", "cancels_us"]].copy()
days["us_share"] = days["cancels_us"] / days["cancels_all"]        # unrounded

US_SHARE = [0.111, 0.595, 0.926, 0.817]
assert days["us_share"].round(3).tolist() == US_SHARE, "us_share moved"

# 4. Findings (one block each, a prediction first)

c = agg.set_index("day")["cancels_all"]
r_nov11 = c["2026-11-13"] / c["2026-11-11"]
r_nov12 = c["2026-11-13"] / c["2026-11-12"]
r_nov14 = c["2026-11-13"] / c["2026-11-14"]
assert round(r_nov11, 1) == 11.1, "ratio to Nov 11 moved"
assert round(r_nov12, 1) == 5.8,  "ratio to Nov 12 moved"
assert round(r_nov14, 1) == 3.5,  "ratio to Nov 14 moved"
assert round(r_nov11) == 11,      "display of the headline ratio moved"

us = agg.set_index("day")["cancels_us"]
recovery = us["2026-11-14"] / us["2026-11-13"]
assert round(recovery, 2) == .25, "recover ratio moved"

UNIT = 250
days["planes_all"] = (days["cancels_all"] / UNIT).round().astype(int)
days["planes_us"]  = (days["cancels_us"]  / UNIT).round().astype(int)
days["planes_other"] = days["planes_all"] - days["planes_us"]
PLANES_ALL   = [4, 7, 40, 11]
PLANES_US    = [0, 4, 37, 9]                        # 0 US planes not in file yet. can be a footer or legend note
PLANES_OTHER = [4, 3, 3, 2]
assert days["planes_all"].tolist()   == PLANES_ALL,   "planes_all moved"
assert days["planes_us"].tolist()    == PLANES_US,    "planes_us moved"
assert days["planes_other"].tolist() == PLANES_OTHER, "planes_other moved"
assert (days["planes_us"] <= days["planes_all"]).all(), "more US planes than planes"

air["rank"] = air.groupby("date")["cancelled"].rank(method="dense", ascending=False).astype(int)                            # Nov 11 rank 5 is a tie (Naysa and SpiceJet, 34 each) that the ticker never shows.
board = air[air["rank"] <= 5].sort_values(["date", "rank"])[["date", "rank", "airline", "cancelled", "cancelled_pct"]]
b13 = board[board["date"] == "2026-11-13"]
assert len(b13) == 5, "Nov 13 board is not 5 rows"
assert b13["airline"].tolist()       == ["American Airlines", "Delta Air Lines", "Southwest", "United", "SkyWest"], "Nov 13 board carriers moved"
assert b13["cancelled"].tolist()     == [1245, 1170, 1167, 1137, 831], "Nov 13 board counts moved"
assert b13["cancelled_pct"].tolist() == [.34, .31, .26, .34, .3], "Nov 13 board pct moved"
assert b13["rank"].tolist() == [1, 2, 3, 4, 5], "Nov 13 ranks moved"

orig["rank"] = orig.groupby("date")["cancelled"].rank(method="dense", ascending=False).astype(int)              # predicted ATL first; ORD first (553 vs 444)
o13 = orig[(orig["date"] == "2026-11-13") & (orig["rank"] <= 5)].sort_values("rank")[["rank", "iata", "airport_name", "cancelled"]]
top5 = o13["cancelled"].sum()
hub_share = top5 / sheet_orig["2026-11-13"]
assert o13["iata"].tolist()      == ["ORD", "ATL", "DFW", "DEN", "CLT"], "Nov 13 origin codes moved"
assert o13["cancelled"].tolist() == [553, 444, 435, 355, 326], "Nov 13 origin counts moved"
assert top5 == 2113,                          "Nov 13 origin top 5 sum moved"
assert round(hub_share, 3) == .254,           "Nov 13 hub share moved"

dest["rank"] = dest.groupby("date")["cancelled"].rank(method="dense", ascending=False).astype(int)                  # predicting ORD this time 427 hit
d13 = dest[(dest["date"] == "2026-11-13") & (dest["rank"] <= 5)].sort_values("rank")[["rank", "iata", "airport_name", "cancelled"]]
dtop5 = d13["cancelled"].sum()
dhub_share = dtop5 / sheet_dest["2026-11-13"]
assert d13["iata"].tolist()      == ["ORD", "DFW", "ATL", "DEN", "LAX"], "Nov 13 destination codes moved"
assert d13["cancelled"].tolist() == [427, 347, 308, 258, 254], "Nov 13 destination counts moved"
assert dtop5 == 1594,                          "Nov 13 destination top 5 sum moved"
assert round(dhub_share, 3) == .199,           "Nov 13 hub share moved"

# 4b. Per-day top 5 (card.csv, all four days)
def top5(df, direction):
    t = df.sort_values(["date", "cancelled", "iata"], ascending=[True, False, True])
    t = t.groupby("date").head(5).copy()
    t["direction"] = direction
    t["rank"] = t.groupby("date").cumcount() + 1       # position 1 to 5, ties broken by iata
    return t

cards = pd.concat([top5(orig, "origin"), top5(dest, "destination")])
print(cards[["date", "direction", "rank", "iata", "cancelled"]].sort_values(["date", "direction", "rank"]).to_string())

# 5. Lock
HEADLINE = {
    "cancels_nov11":  int(agg["cancels_all"].iloc[0]),    # target 895
    "cancels_nov13":  int(agg["cancels_all"].iloc[2]),    # target 9938
    "ratio_nov11":    round(float(r_nov11), 1),   # target 11.1
    "us_share_nov13": round(float(days["us_share"].iloc[2]), 3),   # target .926
    "recovery_us":    round(float(recovery), 2),   # target .25
    "hub_origin":     round(float(hub_share), 3),   # target .254
    "hub_dest":       round(float(dhub_share), 3),   # target .199
}

TARGETS = {
    "cancels_nov11": 895,                               # typed
    "cancels_nov13": 9938,
    "ratio_nov11": 11.1,
    "us_share_nov13": .926,
    "recovery_us": .25,
    "hub_origin": .254,
    "hub_dest": .199
}

for k, v in HEADLINE.items():
    assert v == TARGETS[k], f"{k}: {v} != {TARGETS[k]}"
assert round(HEADLINE["us_share_nov13"] * 100) == 93, "caption percent moved"

# SENSITIVITY: headline ratio from a second source
# prediction: 11.1 (the ratio from the airline sheet sums, one decimal) miss (11.6)
ratio_air = sheet_air["2026-11-13"] / sheet_air["2026-11-11"]                     # Nov 13 sheet sum over Nov 11 sheet sum
assert round(ratio_air, 1) == 11.6, "airline-sheet ratio moved"     # typed after the print
assert ratio_air >= 11, "ratio falls below 11 on the airline sheet"
assert r_nov11 >= 11, "ratio falls below 11 on the aggregates"
# why: Nov 11 coverage is lowest (95%), so the airline sheet gives 11.6. Both clear 11, so the caption can say "more than 11 times as many".

# 6. Hand-off
OUT.mkdir(parents=True, exist_ok=True)
days_out = days[["day", "cancels_all", "cancels_us", "planes_all", "planes_us", "planes_other"]]
board_out = (b13.rename(columns={"date": "day", "airline": "carrier", "cancelled_pct": "pct_cancelled"})
                [["day", "rank", "carrier", "cancelled", "pct_cancelled"]])
card_o = o13.assign(day="2026-11-13", direction="origin")
card_d = d13.assign(day="2026-11-13", direction="destination")
card_out = (cards.assign(day=cards["date"].dt.strftime("%Y-%m-%d"))
                 [["day", "direction", "rank", "iata", "cancelled"]]
                 .sort_values(["day", "direction", "rank"]).reset_index(drop=True))

assert len(card_out) == 40, "card is not 40 rows"
assert card_out["direction"].value_counts().tolist() == [20, 20], "card is not 5 per direction"
assert len(days_out) == 4, "days is not 4 rows"
assert len(board_out) == 5, "board is not 5 rows"
assert card_out.groupby(["day", "direction"]).size().eq(5).all(), "a card is not 5 rows"
assert card_out[(card_out["day"]=="2026-11-13") & (card_out["direction"]=="origin")]["iata"].tolist() == o13["iata"].tolist()
assert card_out[(card_out["day"]=="2026-11-13") & (card_out["direction"]=="destination")]["iata"].tolist() == d13["iata"].tolist(), "Nov 13 destination card moved"

write_atomic(OUT / "days.csv",  days_out.to_csv(index=False))
write_atomic(OUT / "board.csv", board_out.to_csv(index=False))
write_atomic(OUT / "card.csv",  card_out.to_csv(index=False))
write_atomic(OUT / "headline.json", json.dumps(HEADLINE, indent=2) + "\n")

# Read-back: what is on disk is what Stage 3 will read
EXPECTED = {
    # file name: (row count, column list)
    "days.csv":  (4, ["day", "cancels_all", "cancels_us", "planes_all", "planes_us", "planes_other"]),
    "board.csv": (5, ["day", "rank", "carrier", "cancelled", "pct_cancelled"]),
    "card.csv":  (40, ["day", "direction", "rank", "iata", "cancelled"]),
}
for fname, (n_rows, cols) in EXPECTED.items():
    back = pd.read_csv(OUT / fname)
    assert len(back) == n_rows, f"{fname}: rows moved: {len(back)}"
    assert back.columns.tolist() == cols, f"{fname}: columns moved"

with open(OUT / "headline.json") as f:
    back_headline = json.load(f)
assert back_headline == HEADLINE, "headline.json differs from HEADLINE"
assert pd.read_csv(OUT / "days.csv")["cancels_all"].tolist() == CANCELS_ALL, "days.csv values moved"
