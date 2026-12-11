"""explore_himalayan.py: wk48 Stage 2 findings lock. drop/ CSVs -> <table>.csv + headline.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
import numpy as np
import pandas as pd
import json
from stage_helpers import write_atomic

# 0. Config
EXPEDITIONS_PATH  = Path(__file__).parent / "drop" / "expeditions.csv"
MEMBERS_PATH   = Path(__file__).parent / "drop" / "members.csv"
PEAKS_PATH     = Path(__file__).parent / "drop" / "peaks.csv"
OUT        = Path.home() / "TableauData" / "himalayan"
EXPECTED_EXPEDITIONS, EXPECTED_MEMBERS, EXPECTED_PEAKS = 10364, 76519, 468
DUP_EXPEDITION_IDS = {"KANG10101"}
DUP_MEMBER_IDS = {"KANG10101-01"}
ORPHAN_PEAK_IDS = {"SPHU"}
EXPECTED_DEATHS = 1106 # members.died.sum()
EXPECTED_WINDOW_ROWS = 73985 # stage 1 decade table
EXPECTED_WINDOW_DEATHS = 1024 # Stage 1 decade table
EXPECTED_HIGHPOINT_NULLS = 21_833 # members_eda.md
EXPECTED_OTHER_ROWS = 58_834 # non-hired total, Stage 1 decade table

# 1. Load once
# Read every file one time here. Later sections use these frames, never re-read.
df_expeditions = pd.read_csv(EXPEDITIONS_PATH)
df_members = pd.read_csv(MEMBERS_PATH)
df_peaks = pd.read_csv(PEAKS_PATH)

# 2. Shape asserts (the file is what we think it is)
# Row counts against EXPECTED_*
assert len(df_expeditions) == EXPECTED_EXPEDITIONS, "expeditions row count changed"
assert len(df_members) == EXPECTED_MEMBERS, "members row count changed"
assert len(df_peaks) == EXPECTED_PEAKS, "peaks row count changed"
# Keys unique, or the known exceptions named (the exact duplicate set, the exact orphan set)
assert df_expeditions["expedition_id"].duplicated().sum() == len(DUP_EXPEDITION_IDS), "unexpected duplicate expedition_id"
assert set(df_expeditions["expedition_id"][df_expeditions["expedition_id"].duplicated()]) == DUP_EXPEDITION_IDS, "unexpected duplicate expedition_id"
assert set(df_members["member_id"][df_members["member_id"].duplicated()]) == DUP_MEMBER_IDS, "unexpected duplicate member_id"
assert df_members["member_id"].duplicated().sum() == len(DUP_MEMBER_IDS), "duplicate member_id count changed"
assert df_peaks["peak_id"].duplicated().sum() == 0, "unexpected duplicate peak_id"
# Deaths:
assert df_members["died"].sum() == EXPECTED_DEATHS, "member deaths count changed"
# Keys match across files
assert set(df_expeditions["peak_id"]) - set(df_peaks["peak_id"]) == ORPHAN_PEAK_IDS, "unexpected orphan peak_id"
assert set(df_members["expedition_id"]) - set(df_expeditions["expedition_id"]) == set(), "unexpected orphan expedition_id"
assert set(df_members["peak_id"]) - set(df_peaks["peak_id"]) == ORPHAN_PEAK_IDS, "unexpected orphan peak_id"
# Nulls: none where we expect none; counted where we expect some
assert df_expeditions["expedition_id"].isna().sum() == 0, "nulls in expedition_id"
assert df_expeditions["peak_id"].isna().sum() == 0, "nulls in peak_id"
assert df_members["member_id"].isna().sum() == 0, "nulls in member_id"
assert df_members["expedition_id"].isna().sum() == 0, "nulls in expedition_id"
assert df_members["peak_id"].isna().sum() == 0, "nulls in peak_id"
assert df_peaks["peak_id"].isna().sum() == 0, "nulls in peak_id"
assert df_members["highpoint_metres"].isna().sum() == EXPECTED_HIGHPOINT_NULLS, "highpoint_metres null count changed"
# unit: one members row is one person on one expedition (a member-attempt)
assert df_members.duplicated(subset=["member_id", "expedition_id", "year"]).sum() == 0, "members rows not unique by member_id + expedition_id + year"

# 3. Look
# Build the working tables the findings need (matrices, joins, flags).
df_win = df_members[df_members["year"].between(1970, 2019)].copy()
df_win["decade"] = (df_win["year"] // 10) * 10
# Assert the tables add back to the source (totals match step 2).
assert set(df_win["decade"].unique()) == {1970, 1980, 1990, 2000, 2010}, "decade values are not 1970, 1980, 1990, 2000, 2010"
outside = df_members[~df_members["year"].between(1970, 2019)]
assert df_win["died"].sum() + outside["died"].sum() == EXPECTED_DEATHS, "deaths do not add back"
assert len(df_win) + len(outside) == EXPECTED_MEMBERS, "rows do not add back"
assert len(df_win) == EXPECTED_WINDOW_ROWS, "unexpected members count in 1970-2019"
assert df_win["died"].sum() == EXPECTED_WINDOW_DEATHS, "unexpected deaths count in 1970-2019"

# 4. Findings
# 4a. Decade table: hired vs non-hired deaths and ratios
tbl = df_win.groupby(["decade", "hired"]).agg(deaths=("died", "sum"), n=("died", "count")).reset_index()
tbl["rate"] = tbl["deaths"] / tbl["n"] * 1000

wide = tbl.pivot(index="decade", columns="hired", values="rate")
wide["ratio"] = wide[True] / wide[False]

# 4b. Worst peak-year per decade
# targets are derived from output not prediction 
# decade  peak_name  year  hired_deaths  rank
# 1970    Manaslu  1972            11   1.0
# 1980    Everest  1982             5   1.0
# 1990    Everest  1992             5   1.0
# 2000  Kang Guru  2005            11   1.0
# 2010    Everest  2014            17   1.0

ev = df_win[df_win["hired"]].groupby(["decade", "peak_name", "year"])["died"].sum().reset_index(name="hired_deaths")
ev["rank"] = ev.groupby("decade")["hired_deaths"].rank(method="dense", ascending=False)
worst = ev[ev["rank"] == 1]

# 4c staff association

# Staff flag per expedition
staff_n = df_win.groupby(["expedition_id", "year"])["hired"].sum()
has_staff = (staff_n > 0).rename("has_staff")
# Join back to the other members
df_other = df_win[~df_win["hired"]].merge(has_staff, on=["expedition_id", "year"], how="left", validate="many_to_one")
assert len(df_other) == EXPECTED_OTHER_ROWS, "merge changed the row count"
assert df_other["has_staff"].isna().sum() == 0, "some members found no expedition"
assert (~has_staff).sum() == 4856, "no-staff expedition count changed"

# Rate table
rt = df_other.groupby(["decade", "has_staff"]).agg(deaths=("died", "sum"), n=("died", "count")).reset_index()
rt["rate"] = rt["deaths"] / rt["n"] * 1000
rt_wide = rt.pivot(index="decade", columns="has_staff", values="rate")
rt_sum = rt.groupby("decade")[["deaths", "n"]].sum()
oth = tbl[tbl["hired"] == False].set_index("decade")[["deaths", "n"]]
assert (rt_sum == oth).all().all(), "rate table does not add back to the decade table"

# Targets and checks
# targets: since 2000 no staff 10.8 (118/10879), with staff 7.3 (165/22574)
pool = rt[rt["decade"] >= 2000].groupby("has_staff")[["deaths", "n"]].sum()
pool["rate"] = pool["deaths"] / pool["n"] * 1000
# beat 2, 2000s and 2010s, other members per 1,000: no staff 10.3, 11.6 and with staff 6.9, 7.7
assert rt_wide.loc[[2000, 2010], False].round(1).tolist() == [10.3, 11.6], "no-staff rates moved"
assert rt_wide.loc[[2000, 2010], True].round(1).tolist() == [6.9, 7.7], "with-staff rates moved"
# pooled since 2000: no staff 10.8, with staff 7.3
assert pool["rate"].round(1).tolist() == [10.8, 7.3], "pooled rates moved"

# 4d. Year table for the peak chart: deaths per year, hired vs other
yr = df_win.groupby(["year", "hired"])["died"].sum().unstack(fill_value=0)
yr.columns = ["deaths_other", "deaths_hired"]
yr["deaths_all"] = yr["deaths_other"] + yr["deaths_hired"]
yr["decade"] = (yr.index // 10) * 10

# targets (from printed yr):
#   years: 50   total deaths: 1024   hired deaths: 281
#   most deaths in one year: 34 (year(s) 1985, 1989, 1992, 2005, 2006)
#   2014: 24 hired of 33 all

# 5. Lock
# One assert per number the viz will state, message names what moved.
# hired rate per 1,000, 1970s to 2010s: 169.1, 60.2, 35.6, 12.2, 9.0
assert wide[True].round(1).tolist() == [169.1, 60.2, 35.6, 12.2, 9.0], "hired rates moved"

# non-hired rate per 1,000, 1970s to 2010s: 28.8, 20.9, 13.1, 8.2, 8.7
assert wide[False].round(1).tolist() == [28.8, 20.9, 13.1, 8.2, 8.7], "non-hired rates moved"

# ratio chips, 1970s to 2010s: 5.9, 2.9, 2.7, 1.5, 1.0
assert wide["ratio"].round(1).tolist() == [5.9, 2.9, 2.7, 1.5, 1.0], "ratio chips moved"

# headline 6x 1970s death ratio
assert round(wide.loc[1970, "ratio"]) == 6, f"headline 6x moved, got {wide.loc[1970, 'ratio']:.2f}"

# hired member-attempts: 343, 781, 1,321, 4,518, 8,188
hi = tbl[tbl["hired"] == True].set_index("decade")
ot = tbl[tbl["hired"] == False].set_index("decade")
assert hi["n"].tolist() == [343, 781, 1321, 4518, 8188], "hired member-attempts moved"
# other member-attempts: 3,366, 9,590, 12,425, 16,809, 16,644
assert ot["n"].tolist() == [3366, 9590, 12425, 16809, 16644], "other member-attempts moved"
# hired deaths: 58, 47, 47, 55, 74
assert hi["deaths"].tolist() == [58, 47, 47, 55, 74], "hired deaths moved"
# other deaths: 97, 200, 163, 138, 145
assert ot["deaths"].tolist() == [97, 200, 163, 138, 145], "other deaths moved"


# worst peak-year per decade (peak_name, year, hired deaths)
assert worst["decade"].is_unique, "a decade has a tie for worst peak-year."
assert worst["peak_name"].tolist() == ["Manaslu", "Everest", "Everest", "Kang Guru", "Everest"], "worst peak names moved"
assert worst["year"].tolist() == [1972, 1982, 1992, 2005, 2014], "worst peak years moved"
assert worst["hired_deaths"].tolist() == [11, 5, 5, 11, 17], "worst peak deaths moved"

assert len(yr) == 50, "year count moved"
assert yr["deaths_all"].sum() == EXPECTED_WINDOW_DEATHS, "year deaths do not add back to the window"
assert yr["deaths_hired"].sum() == hi["deaths"].sum(), "hired deaths by year do not add to the decade table"
assert yr["deaths_other"].sum() == ot["deaths"].sum(), "other deaths by year do not add to the decade table"
assert yr.groupby("decade")["deaths_hired"].sum().tolist() == [58, 47, 47, 55, 74], "hired deaths by decade moved"
assert yr["deaths_all"].max() == 34, "peak year moved"
assert yr.loc[2014, ["deaths_hired", "deaths_all"]].tolist() == [24, 33], "2014: 24 hired of 33 all"

# Sensitivity: refit or recount without the shaky part (small n, one event, one row) and assert the story holds.
# targets: caption numbers, by hand from the decade table
#   deaths per year = (hired deaths + other deaths) / 10
#   1970: (58 + 97) / 10 = 15.5
#   1980: (47 + 200) / 10 = 24.7
#   1990: (47 + 163) / 10 = 21.0
#   2000: (55 + 138) / 10 = 19.3
#   2010: (74 + 145) / 10 = 21.9
#   growth, member-attempts 2010s over 1970s:
#   (16,644 + 8,188) / (3,366 + 343) = 6.7
# The caption holds. "15 to 25 a year" covers 15.5 through 24.7, and "about 7×" is fair for 6.7.
assert (yr.groupby("decade")["deaths_all"].mean()).round(1).tolist() == [15.5, 24.7, 21.0, 19.3, 21.9], "deaths per year by decade moved"
assert round((hi["n"] + ot["n"]).loc[2010] / (hi["n"] + ot["n"]).loc[1970], 1) == 6.7, "member-attempt growth moved"

# --- 5b: sensitivity, 1970s without Manaslu 1972 --- hired Manaslu 1972 rows only
# targets: (58 - 11) / (343 - 12) × 1000 = 142.0
# Ratio against the non-hired 28.8: 142.0 / 28.8 = 4.9
# rule: ratio >= 3.0, the only decade above 3.0 in the table is the 1970s

is_manaslu72_hired = df_win["hired"] & (df_win["peak_name"] == "Manaslu") & (df_win["year"] == 1972)
sens_hi = df_win[(df_win["decade"] == 1970) & df_win["hired"] & ~is_manaslu72_hired]
hi_rate_wo = sens_hi["died"].sum() / len(sens_hi) * 1000
ratio_wo = hi_rate_wo / wide.loc[1970, False]
assert round(hi_rate_wo, 1) == 142.0, f"expected 142.0, got {hi_rate_wo:.1f}"
assert ratio_wo >= 3.0, f"1970s ratio without Manaslu 1972 fell below 3.0, got {ratio_wo:.1f}"

# 6. Hand-off
OUT.mkdir(parents=True, exist_ok=True)

# 6a. decades.csv: one row per decade
#   columns: decade, hired_deaths, hired_n, hired_rate, other_deaths, other_n, other_rate, ratio,
#            worst_peak, worst_year, worst_hired_deaths
decades = (
    hi[["deaths", "n", "rate"]]
    .rename(columns={"deaths": "hired_deaths", "n": "hired_n", "rate": "hired_rate"})
    .join(
        ot[["deaths", "n", "rate"]].rename(
            columns={"deaths": "other_deaths", "n": "other_n", "rate": "other_rate"}
        )
    )
    .join(wide[["ratio"]])
    .join(
        worst.set_index("decade")[["peak_name", "year", "hired_deaths"]].rename(
            columns={
                "peak_name": "worst_peak",
                "year": "worst_year",
                "hired_deaths": "worst_hired_deaths",
            }
        )
    )
    .reset_index()
)
assert len(decades) == 5, "decades.csv row count moved"

# 6b. years.csv: one row per year
#   columns: year, deaths_other, deaths_hired, deaths_all, decade
years = yr.reset_index()
assert len(years) == 50, "years.csv row count moved"

# 6c. staff.csv: beat 2, other members' rate by decade, with and without staff on the expedition
#   rows: 2000 and 2010. columns: decade, no_staff_rate, with_staff_rate
staff = (
    rt_wide.rename(columns={False: "no_staff_rate", True: "with_staff_rate"})
    .loc[[2000, 2010], ["no_staff_rate", "with_staff_rate"]]
    .reset_index()
)
assert staff["decade"].tolist() == [2000, 2010], "staff.csv decade rows moved"
assert list(staff.columns) == ["decade", "no_staff_rate", "with_staff_rate"], "staff.csv columns moved"

# 6d. headline.json: every number the title, cards and caption will quote
# targets: since 2000 no staff 10.8 (118/10879), with staff 7.3 (165/22574)
#   unrounded: no staff 118 / 10879 × 1000 = 10.847, with staff 165 / 22574 × 1000 = 7.309  (three decimals)
#   (10.847 - 7.309) / 10.847 = 32.6% less with staff  (one decimal)
headline = {
    "ratio_1970s": float(round(wide.loc[1970, "ratio"], 1)),
    "ratio_1970s_wo_manaslu": float(round(ratio_wo, 1)),
    "peak_deaths": int(yr["deaths_all"].max()),
    "peak_years": yr.index[yr["deaths_all"] == yr["deaths_all"].max()].tolist(),
    "y2014_hired": int(yr.loc[2014, "deaths_hired"]),
    "y2014_all": int(yr.loc[2014, "deaths_all"]),
    "deaths_per_year_by_decade": (
        (yr.groupby("decade")["deaths_all"].sum() / 10).round(1).tolist()
    ),
    "attempt_growth": float(round((hi["n"] + ot["n"]).loc[2010] / (hi["n"] + ot["n"]).loc[1970], 1)),
    "pooled_no_staff": float(round(pool.loc[False, "rate"], 1)),
    "pooled_with_staff": float(round(pool.loc[True, "rate"], 1)),
    "pct_less_with_staff": float(round(
        (pool.loc[False, "rate"] - pool.loc[True, "rate"]) / pool.loc[False, "rate"] * 100,
        1,
    )),
}
assert headline["ratio_1970s"] == 5.9, "headline ratio moved"
assert headline["ratio_1970s_wo_manaslu"] == 4.9, "Manaslu sensitivity ratio moved"
assert headline["peak_deaths"] == 34, "headline peak deaths moved"
assert headline["peak_years"] == [1985, 1989, 1992, 2005, 2006], "headline peak years moved"
assert headline["y2014_hired"] == 24, "headline 2014 hired deaths moved"
assert headline["y2014_all"] == 33, "headline 2014 all deaths moved"
assert headline["deaths_per_year_by_decade"] == [15.5, 24.7, 21.0, 19.3, 21.9], "headline deaths per year moved"
assert headline["attempt_growth"] == 6.7, "headline attempt growth moved"
assert headline["pooled_no_staff"] == 10.8, "headline pooled no-staff rate moved"
assert headline["pooled_with_staff"] == 7.3, "headline pooled with-staff rate moved"
assert headline["pct_less_with_staff"] == 32.6, "pct less with staff moved"

write_atomic(OUT / "decades.csv", decades.to_csv(index=False))
write_atomic(OUT / "years.csv", years.to_csv(index=False))
write_atomic(OUT / "staff.csv", staff.to_csv(index=False))
write_atomic(OUT / "headline.json", json.dumps(headline, indent=2) + "\n")
