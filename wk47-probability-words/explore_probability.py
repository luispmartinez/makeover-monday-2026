"""explore_probability.py: wk47 Stage 2 findings lock. Raw CSVs -> phrases.csv + headline.json"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
import numpy as np
import pandas as pd
import json   
from stage_helpers import write_atomic

# 0. Config
PAIR_PATH  = Path(__file__).parent / "raw" / "pairwise_comparisons.csv"
ABS_PATH   = Path(__file__).parent / "raw" / "absolute_judgements.csv"
OUT        = Path.home() / "TableauData" / "wk47-probability-words"
EXPECTED_PAIRS, EXPECTED_ABS, N_RESP, N_TERMS = 51_740, 98_306, 5_174, 19
PAIRS_PER_RESP = 10
ABS_PER_RESP = 19
N_CONSISTENT = 5_000
BT_TOL, BT_MAX_ITER = 1e-10, 10_000
EXPECTED_STRENGTH = [ 0.02,  5.91, -5.85,  1.38, -3.02, -0.76,  4.53, -4.33, -3.84,  2.74, -3.13, -0.43,
 -0.73,  2.65,  1.,   -3.89, -2.77,  3.26,  7.24]
SENS_TOL = 0.15
# 1. Load once
df_pair = pd.read_csv(PAIR_PATH)
df_abs = pd.read_csv(ABS_PATH)
# 2. Shape asserts (pairs, respondents, terms, 10 pairs and 19 rows per respondent, join keys match)
assert len(df_pair) == EXPECTED_PAIRS, "pairwise row count changed"
assert len(df_abs) == EXPECTED_ABS, "absolute row count changed"
assert df_pair.response_id.nunique() == N_RESP, "pairwise respondent count changed"
assert df_abs.response_id.nunique() == N_RESP, "absolute respondent count changed"
assert df_pair.groupby("response_id").size().eq(PAIRS_PER_RESP).all(), "pairwise respondent has wrong pair count"
assert df_abs.groupby("response_id").size().eq(ABS_PER_RESP).all(), "absolute respondent has wrong row count"
assert PAIRS_PER_RESP * N_RESP == EXPECTED_PAIRS
assert ABS_PER_RESP * N_RESP == EXPECTED_ABS
is_valid = (df_pair.selected == df_pair.term1) | (df_pair.selected == df_pair.term2)
assert is_valid.sum() == EXPECTED_PAIRS, "selected is not one of the pair"
assert set(df_pair.response_id) == set(df_abs.response_id), "respondent IDs differ between files"
pair_terms = set(df_pair.term1) | set(df_pair.term2)
abs_terms  = set(df_abs.term)
assert pair_terms == abs_terms, "phrases differ between files"
assert len(pair_terms) == N_TERMS, "not 19 phrases"
assert df_abs.isna().sum().sum() == 0, "nulls in absolute"
assert df_pair.isna().sum().sum() == 0, "nulls in pairwise"
terms_differ = df_pair.term1 != df_pair.term2
assert terms_differ.sum() == EXPECTED_PAIRS, "a pair compares a phrase with itself"
first = df_pair[df_pair.pair_id == 1]
tenth = df_pair[df_pair.pair_id == 10]
assert len(first) == N_RESP, "pair 1 row count off"
assert len(tenth) == N_RESP, "pair 10 row count off"
joined = first.merge(tenth, on="response_id", suffixes=("_first", "_tenth"))
swapped = (joined.term1_first == joined.term2_tenth) & (joined.term2_first == joined.term1_tenth)
assert swapped.sum() == N_RESP, "pair 10 is not pair 1 swapped"
same_answer = joined.selected_first == joined.selected_tenth
assert same_answer.sum() == N_CONSISTENT, "repeated-pair agreement count changed"

# 3. Look (wins and games matrices)
TERMS = sorted(pair_terms)
IDX = {term: i for i, term in enumerate(TERMS)}

def build_matrices(df):
    W = np.zeros((N_TERMS, N_TERMS), dtype=int)
    for row in df.itertuples():
        winner = row.selected
        if winner == row.term1:
            loser = row.term2
        else:
            loser = row.term1
        W[IDX[winner], IDX[loser]] += 1
    N = W + W.T
    return W, N
W, N = build_matrices(df_pair)
assert W.sum() == EXPECTED_PAIRS, "wins do not add up to the pair count"
assert np.diag(W).sum() == 0, "a phrase beats itself"
assert (N > 0).sum() == N_TERMS * (N_TERMS - 1), "some pair never met"
assert W.sum(axis=1).min() > 0, "a phrase never wins"
assert W.sum(axis=0).min() > 0, "a phrase never loses"

# 4. Findings
# 4a. Bradley-Terry
def fit_bt(W, N):
    """Log-strengths per phrase (mean 0), and whether the loop converged."""
    p = np.ones(N_TERMS)
    wins = W.sum(axis=1)
    for step in range(BT_MAX_ITER):
        p_old = p.copy()
        for i in range(N_TERMS):
            denom = (N[i] / (p + p[i])).sum()     # sum over every opponent of N[i, j] / (p[i] + p[j])
            p[i]  = wins[i]/denom        # phrase i's wins divided by denom
        p /= np.exp(np.log(p).mean())  # normalize by the geometric mean
        change = np.max(np.abs(np.log(p) - np.log(p_old)))
        if change < BT_TOL:       # largest change in log p since p_old
            return np.log(p), True
    return np.log(p), False

strength, converged = fit_bt(W, N)
assert converged, "Bradley-Terry did not converge"
assert abs(strength.mean()) < 1e-9, "scores are not centered"
assert np.allclose(strength, EXPECTED_STRENGTH, atol=0.006), "strength scores moved from the locked values"


# 4b. Win rate and votes
votes    = N.sum(axis=1)   # times each phrase was shown (N row sums)
win_rate = W.sum(axis=1)/votes   # wins divided by votes
# targets: Will Happen 0.976 on 5,402 votes; Almost No Chance 0.040 on 5,585

# 4c. Median and middle half
g = df_abs.groupby("term").probability
median = g.median().reindex(TERMS)
p25    = g.quantile(0.25).reindex(TERMS)
p75    = g.quantile(0.75).reindex(TERMS)
assert g.size().eq(N_RESP).all(), "a phrase lost answers"
# targets: Will Happen 100; About Even 50, 50 to 50; Realistic Possibility 60, 40 to 75; Almost No Chance 2

# 4d. Assemble
phrases = pd.DataFrame({"strength": strength, "win_rate": win_rate, "votes": votes,
                        "median": median.values, "p25": p25.values, "p75": p75.values}, index=TERMS)
phrases["rank_pair"] = phrases.strength.rank(ascending=False, method="first").astype(int)
phrases = phrases.sort_values("rank_pair")
assert phrases.rank_pair.is_unique and len(phrases) == N_TERMS
phrases["gap_strength"] = phrases["strength"].diff(-1)   # this row minus the next row (.diff(-1), reading down)
phrases["gap_median"]   = phrases["median"].diff(-1)   # same idea on median
phrases[["rank_pair", "strength", "gap_strength", "median", "gap_median"]]


# 5. Lock (asserts: biggest leap Could Happen to Unlikely, About Even spread 0, Realistic Possibility 40 to 75)
# 5a. Biggest leap
assert phrases.gap_strength.idxmax() == "Could Happen", "max gap failed"
assert phrases.gap_median.idxmax() == "Could Happen", "median gap failed"

# 5b. About Even: everyone says 50
about = phrases.loc["About Even"]
assert about["median"] == 50 and about["p25"] == 50 and about["p75"] == 50, "About Even spread is no longer 50 to 50"

# 5c. Realistic Possibility: the wide one
real = phrases.loc["Realistic Possibility"]
assert real["p25"] == 40 and real["p75"] == 75, "did not meet the quantile"

W9, N9 = build_matrices(df_pair[df_pair.pair_id != 10])
strength9, converged9 = fit_bt(W9, N9)
shift = np.max(np.abs(strength9 - strength))   # largest absolute difference between strength9 and strength
assert converged9, "refit without pair 10 did not converge"
assert shift < SENS_TOL, "drop in repeated pair changed more than scores allowed"


# 6. Hand-off
OUT.mkdir(parents=True, exist_ok=True)

csv_text = phrases.to_csv(index_label="phrase")     # with no path, to_csv returns the text
write_atomic(OUT / "phrases.csv", csv_text)

leap_from = phrases.gap_strength.idxmax()                      # "Could Happen"
names     = list(phrases.index)                                # the 19 phrases in rank order
leap_to   = names[names.index(leap_from) + 1]                  # the phrase one place down

headline = {
    "respondents": N_RESP,
    "leap":        {"from": leap_from, "to": leap_to, "strength": float(phrases.loc[leap_from, "gap_strength"]), "median": float(phrases.loc[leap_from, "gap_median"])},
    "about_even":  {"median": float(about["median"]), "spread": float(about["p75"] - about["p25"])},
    "realistic":   {"p25": float(real["p25"]), "p75": float(real["p75"]), "spread": float(real["p75"] -real["p25"])},
    "repeat":      {"agree": int(same_answer.sum()), "of": N_RESP},
}

assert headline["leap"]["median"] == phrases.gap_median.max(), "median drifted"
write_atomic(OUT / "headline.json", json.dumps(headline, indent=2))