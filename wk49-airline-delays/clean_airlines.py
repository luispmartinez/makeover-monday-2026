"""clean_airlines.py: wk49 Stage 0/1 cleaning. raw/Airline_Delays_FlightAware.xlsx -> drop/*.csv
Comments only: you write the code. Replace each ___.
Why this file exists (what the Stage 1 look found, 2026-12-11):
  - 5 sheets: Aggregates (4 rows, one per day) and By Airline / By Origin Airport / By Destination Airport
    (top ~100 rows per day, 4 days: 2026-11-11 to 2026-11-14).
  - On both airport sheets the column named "Airline" holds AIRPORT names, e.g. "Heathrow (LHR)". Rename it.
  - Aggregates headers carry a trailing space ("Total Delays ") and long names. Shorten.
  - "Row ID" is an index. Drop it (scan_and_profile also excludes it, belt and braces).
  - By Airline has 399 rows (2026-11-14 has 99, the others 100). Do NOT pad it. Note it in EXPECTED_*.
  - % columns are fractions 0..1 rounded to 2 decimals. # Cancelled / % Cancelled is a NOISY estimate of flights
    scheduled (a 2-decimal rounding on a small count swings it a lot). Do not compute it here. Stage 2 decides.
Rules: clean_text() is for text columns only; the airport/airline names are labels, so pass exclude=[...] for them
  (clean_text lowercases anything with <= 15 levels, and these have 180+, but exclude anyway, on purpose).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
import pandas as pd
from clean_toolkit import clean_text, write_clean

# 0. Config
RAW = Path(__file__).parent / "raw" / "Airline Delays FlightAware.xlsx"   #(gitignored raw/)
DROP = Path(__file__).parent / "drop"        #(holds ONLY the cleaned files the scanner should profile)
EXPECTED_ROWS = {"aggregates": 4, "airline": 399, "origin": 400, "dest": 400}   # from the Stage 1 printout above
EXPECTED_DAYS = sorted(pd.to_datetime(["2026-11-11", "2026-11-12", "2026-11-13", "2026-11-14"])) #as a sorted list of Timestamps.
TABLES = [
    ("Aggregates",             "A:E", "aggregates"),
    ("By Airline",             "B:G", "airline"),
    ("By Origin Airport",      "B:G", "origin"),
    ("By Destination Airport", "B:G", "dest"),
]

CLEAN_EXCLUDE = ("airline", "airport", "airport_name", "iata")   # labels: leave them alone


# 1. Load once: pd.read_excel(RAW, sheet_name=None) -> dict of frames. Assert the 5 sheet names, exactly.
tables = {}
for sheet, cols, name in TABLES:
    t = pd.read_excel(RAW, sheet_name=sheet, usecols=cols)
    assert len(t) == EXPECTED_ROWS[name], f"{name}: row count changed"
    tables[name] = t

# 2. Tidy each sheet
COMMON = {"Date": "date", "# Cancelled": "cancelled", "% Cancelled": "cancelled_pct", "# Delayed": "delayed", "% Delayed": "delayed_pct"}
RENAMES = {
    "airline": COMMON | {"Airline": "airline"},
    "origin":  COMMON | {"Airline": "airport"},
    "dest":    COMMON | {"Airline": "airport"},
}

for name, mapping in RENAMES.items():
    tables[name] = tables[name].rename(columns=mapping)

tables["aggregates"] = tables["aggregates"].rename(columns={
    "Day": "day",
    "Total Delays ": "delays_all",
    "Total Delays within, into, or out of the United States": "delays_us",
    "Total Cancellations": "cancels_all",
    "Total cancellations within, into, or out of the United States": "cancels_us",
    
})

agg = tables["aggregates"]
assert (agg["cancels_us"] <= agg["cancels_all"]).all(), "US cancels exceed all cancels"
assert (agg["delays_us"] <= agg["delays_all"]).all(), "US delays exceed all delays"

for name, t in tables.items():
    col = "day" if name == "aggregates" else "date"
    assert pd.api.types.is_datetime64_any_dtype(t[col]), f"{name}: {col} is not a datetime"
    assert sorted(t[col].unique()) == EXPECTED_DAYS, f"{name}: days changed"

for name in ["airline", "origin", "dest"]:
    for col in ["cancelled_pct", "delayed_pct"]:
        assert tables[name][col].between(0, 1).all(), f"{name}: {col} outside 0 to 1"

for name in ["origin", "dest"]:
    parts = tables[name]["airport"].str.extract(r"^(?P<airport_name>.*?)\s*\((?P<iata>[A-Z]{3})\)$")
    assert not parts.isna().any().any(), f"{name}: an airport has no code"
    tables[name]["airport_name"] = parts["airport_name"]
    tables[name]["iata"] = parts["iata"]
    

# "pct == 1 rows are real: Air Borealis (19 and 21 flights) and Crown Airlines (1 and 3). Keep them. Stage 2 must not rank carriers by % cancelled without a minimum count."

# 3. Log and write
clean, logs = {}, {}
for name, t in tables.items():
    clean[name], logs[name] = clean_text(t, exclude=CLEAN_EXCLUDE)
    print(name); print(logs[name].to_string())
for name, df in clean.items():
    write_clean(df, DROP, f"{name}.csv")
    print("wrote", name)
