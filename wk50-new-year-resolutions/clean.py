"""clean.py: drop a file in raw/, get a cleaned file in drop/ and a cleaning log.

Scaffold for Luis to fill in. Each function has a docstring, a PREDICT line
(write your guess before you run it), and raise NotImplementedError until
you write the body. Section numbers follow the explore.py layout (0 to 6).

Flags are added as new columns. Nothing is deleted from the data here;
rows are only flagged, so Stage 2 decides what to exclude.
"""
import re
from pathlib import Path

import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))

import clean_toolkit as ct
from stage_helpers import write_atomic

# ---- 0. config ------------------------------------------------------------
RAW_DIR = Path("raw")
DROP_DIR = Path("drop")
LOG_NAME = "cleaning_log.md"

SCI_ID = r"^\d+[,.]\d+E\+\d+$"          # IDs that Excel turned into 5,50363E+17
CORRUPT_TEXT = r"\?\?|_\?"              # text damaged by an encoding round trip
RETWEET = r"^RT @"
HANDLE_OR_LINK = r"@\w+|http\S+"
DATE_FORMAT = "%m/%d/%Y"                # explicit; never let pandas guess

FILES = {
    "New_Year_Resolutions": {
        "date_col": "tweet_date",
        "null_col": "retweet_count",
        "text_col": "text",
        "expected_rows": 5002,
    },
}


# ---- 1. load --------------------------------------------------------------
def load(path):
    """Read a csv with encoding utf-8-sig. Return a DataFrame.
    
    PREDICT: 5,002 rows, 8 columns, first header clean (no BOM).
    I predict 5002 rows and 8 columns
    """
    
    df = pd.read_csv(path, encoding="utf-8-sig")
    return df
    


# ---- 2. headers -----------------------------------------------------------
def clean_headers(df):
    """Strip whitespace and any BOM from column names. Return df.
    Nothing will change
    PREDICT: nothing changes once load() reads utf-8-sig. Say so in the log.
    """
    df.columns = df.columns.str.strip().str.replace("\ufeff", "")
    return df


# ---- 3. broken ids --------------------------------------------------------
def find_broken_ids(df):
    """Return the names of columns whose values match SCI_ID.

    PREDICT: ['tweet_id']. Then add a new column row_id (1 to n) and log that
    tweet_id cannot be repaired. Check: unique tweet_id values vs rows.
    """
    broken = []
    for col in df.columns:
        if df[col].astype(str).str.match(SCI_ID).any():
            broken.append(col)
    return broken


# ---- 4. dates -------------------------------------------------------------
def parse_dates(df, col):
    """Parse col with DATE_FORMAT. Raise if any value fails. Return df.
    0 Failures
    PREDICT: 0 failures; min 2014-12-21, max 2015-01-02.
    """
    df[col] = pd.to_datetime(df[col], format=DATE_FORMAT, errors="raise")
    return df


# ---- 5. null patterns -----------------------------------------------------
def null_by(df, col, by):
    """Return the share of nulls in col for each value of by.

    PREDICT for retweet_count by tweet_date: 1.00 through Dec 29, then about
    0.81, 0.07, 0.00. A null pattern that follows a column is a collection
    artifact: flag it in the log, do not impute.
    """
    return df[col].isna().groupby(df[by]).mean()


# ---- 6. text flags --------------------------------------------------------
def flag_text(df, col):
    """Add boolean columns: is_corrupt, is_rt, has_handle_or_link.

    PREDICT: is_corrupt 828 rows; is_rt about 13% of rows.
    """
    df["is_corrupt"] = df[col].str.contains(CORRUPT_TEXT, na=False)
    df["is_rt"] = df[col].str.contains(RETWEET, na=False)
    df["has_handle_or_link"] = df[col].str.contains(HANDLE_OR_LINK, na=False)
    return df


# ---- 7. duplicates --------------------------------------------------------
def flag_duplicates(df, col):
    """Add is_dup_text (True on the second and later copies). Return df.

    PREDICT: exactly 1 duplicated text (the supper club retweet).
    """
    df["is_dup_text"] = df[col].duplicated()
    return df


# ---- 8. write -------------------------------------------------------------
def write_clean(df, name, log_lines):
    """Write the cleaned csv to drop/<name>_clean.csv through a temp file
    then rename (atomic), and write the log as a markdown list.
    """
    
    path = ct.write_clean(df, DROP_DIR, f"{name}_clean.csv")
    write_atomic( DROP_DIR/ f"{name}_{LOG_NAME}", "\n".join(log_lines) + "\n")
    return path

# ---- main: every file in raw/ ---------------------------------------------
def main():
    DROP_DIR.mkdir(exist_ok=True)
    for path in sorted(RAW_DIR.glob("*.csv")):
        log = [f"# Cleaning log: {path.name}"]
        df = load(path)
        cfg = FILES.get(path.stem)
        assert cfg is not None, f"NEW FILE: {path.name} has no entry in FILES. Add one first."
        assert len(df) == cfg["expected_rows"], f"{path.name}: {len(df)} rows, expected {cfg['expected_rows']}"
        dc, nc, tc = cfg["date_col"], cfg["null_col"], cfg["text_col"]
        df = clean_headers(df)
        broken = find_broken_ids(df)
        log.append(f"- ids in scientific notation: {broken}; cannot be repaired, added row_id (1 to n)")
        df["row_id"] = range(1, len(df) + 1)
        df = parse_dates(df, dc)
        log.append(f"- dates parsed with {DATE_FORMAT}: {df[dc].min():%Y-%m-%d} to {df[dc].max():%Y-%m-%d}")
        shares = null_by(df, nc, dc)
        log.append(f"- {nc} null on {int((shares == 1.00).sum())} of {len(shares)} days; nulls follow the date, so a collection artifact; not imputed")
        df = flag_text(df, tc)
        log.append(f"- flagged {int(df['is_corrupt'].sum())} corrupt, {int(df['is_rt'].sum())} retweets, {int(df['has_handle_or_link'].sum())} with a handle or link")
        df = flag_duplicates(df, tc)
        log.append(f"- flagged {int(df['is_dup_text'].sum())} duplicated text rows")
        write_clean(df, path.stem, log)


if __name__ == "__main__":
    main()
