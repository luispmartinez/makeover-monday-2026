"""clean_himalayan.py: wk48 himalayan. Raw .csv -> three clean csv files """
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
import pandas as pd
from clean_toolkit import clean_text, top_repeated, write_clean, NA_STRINGS

# 0. Config
INPUT_PATH     = Path(__file__).parent / "raw"
OUTPUT_FOLDER = "~/TableauData/himalayan/clean"
DROP_FOLDER    = Path(__file__).parent / "drop"        # scanner input: clean file only
CLEAN_EXCLUDE = ("peak_id", "expedition_id", "peak_name",
                 "member_id", "m", "autumn", "falling rock/ice")          # columns clean_text must leave alone (IDs, URLs?)

# (sheet, skiprows, nrows)
TABLES = [
    ("peaks.csv",      "peaks"),
    ("members.csv",     "members"),
    ("expeditions.csv",   "expeditions"),
]                   # the three entries
EXPECTED_ROWS = {"peaks": 468, "members": 76519, "expeditions": 10364}             # keyed by the output name


# 1. Read: loop over TABLES
tables = {}
for filename, name in TABLES:
    t = pd.read_csv(INPUT_PATH / filename)
    print(t.columns.tolist())
    assert len(t) == EXPECTED_ROWS[name], f"{name}: row count changed"
    tables[name] = t


# 2. Text hygiene
clean, logs = {}, {}
for name, t in tables.items():
    clean[name], logs[name] = clean_text(t, na_strings=NA_STRINGS| {"-"}, exclude=CLEAN_EXCLUDE)
    print(name); print(logs[name].to_string())
assert all(len(logs[name]) == 0 for name in logs), "some columns had unexpected values"
assert clean["peaks"]["peak_id"].is_unique, "peak_id is not unique"
duplicate_expeditions = clean["expeditions"]["expedition_id"].value_counts()
duplicate_expeditions = duplicate_expeditions[duplicate_expeditions > 1]
assert duplicate_expeditions.to_dict() == {"KANG10101": 2}, "unexpected duplicated expedition_id"
peak_ids = set(clean["peaks"]["peak_id"])
missing_peak_ids = (
    set(clean["expeditions"]["peak_id"]) | set(clean["members"]["peak_id"])
) - peak_ids
assert missing_peak_ids == {"SPHU"}, "unexpected peak_id values outside peaks"
assert clean["members"]["died"].sum() == (
    clean["expeditions"]["member_deaths"].sum()
    + clean["expeditions"]["hired_staff_deaths"].sum()
) == 1106, "member deaths do not reconcile"


# 3. Write clean files
for name, df in clean.items():
    write_clean(df, OUTPUT_FOLDER, f"{name}.csv")
    write_clean(df, DROP_FOLDER, f"{name}.csv")
    print("wrote", name)