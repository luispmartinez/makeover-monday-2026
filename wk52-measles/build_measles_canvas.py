"""build_measles_canvas.py: wk52 Stage 3. years.csv, wall.csv, headline.json -> canvas CSV, palette, color map

Complete except section 3: replace each ___ there (and TITLE). The asserts under each blank tell you if it is right.
After each blank, tell Claude and answer one quiz question before the next.
Run from this folder, venv active:  python3 build_measles_canvas.py

The view: the virus alone (p.Year = 0). Click a spike for the state trellis, with that year marked. Click the coil to reset.

Tableau (when the CSV is ready)
  Parameter  p.Year   integer, current value 0
  Show       [when]="always" OR ([when]="idle" AND [p.Year]=0)
             OR ([when]="selected" AND INT([place])<=[p.Year]) OR ([when]="lit" AND INT([place])=[p.Year])
             -> Filters, True
  Click      IF [click]="none" THEN [p.Year] ELSE INT([click]) END      -> Detail
  Action     Change parameter on select: p.Year from Click, aggregation Attribute
  GEOM calc, Path = point_order, Detail = poly_id, size 1000 x 1340, tooltips off
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLKIT = HERE.parent / "toolkit"
sys.path.insert(0, str(TOOLKIT))

import pandas as pd

from canvas_helpers import Canvas, nudge, contrast, validate_canvas, to_latlon, write_canvas, preview
from title_glyphs import TitleFont

# 0. Config ------------------------------------------------------------------
WEEK = HERE.name                                   # colour_step.py looks for this folder name
OUT = Path.home() / "TableauData" / WEEK
W, H_PX, DEG_PX, ROW_BUDGET = 1000, 1340, 10, 500_000
TITLE = "MEASLES RISE? VACCINE, ITS DEMISE"                                      # YOURS: the finding
SUBTITLE = "Each spike is a year, 1912 to 2022. A longer spike means more measles in the median state."
HINT = "Click a spike"
SOURCE_LINE = "Source: Project Tycho and CDC, via Our World in Data. 2026 count: CDC."
CREDIT = "Created by Luis Pablo Martinez"
title_font = TitleFont(TOOLKIT / "fonts" / "Anton-Regular.ttf")
body = TitleFont(TOOLKIT / "fonts" / "BarlowCondensed-Medium.ttf", steps=3)

# 1. Load the hand-off -------------------------------------------------------
years = pd.read_csv(OUT / "years.csv")
wall = pd.read_csv(OUT / "wall.csv")
HEAD = json.loads((OUT / "headline.json").read_text())
YEARS = years.year.tolist()
N = len(YEARS)
STATES = sorted(wall.state.unique())
MED_MAX, RATE_MAX = years.median_rate.max(), wall.case_rate.max()
assert YEARS == list(range(1912, 2023)), "years.csv: years moved"
assert len(STATES) == 50 and len(wall) == years.n_states.sum(), "wall.csv and years.csv disagree"
assert round(float(RATE_MAX), 1) == HEAD["peak_rate"], "wall.csv and headline.json disagree"

# 2. Layout (pixels) ---------------------------------------------------------
CX, CY = 500, 420                     # virus centre
R, L_MIN, L_MAX = 125, 4, 150         # body radius, shortest spike, extra length of the longest
WALL_LEFT, WALL_TOP = 35, 745         # top left of the trellis
COLS, PANEL_W, PANEL_H = 10, 94, 112  # 50 states: 10 across, 5 down
PLOT_W, PLOT_H = 84, 86               # the area chart inside each panel

# 3. YOURS: the data-driven geometry -----------------------------------------
# 3a. The angle of one year's spike, in radians. 1912 points straight up, then clockwise, N equal steps.
#     y grows downward, so "up" is -pi/2 and clockwise means the angle increases.
def spike_angle(year):
    share = (year - 1912) / N      # steps from the first year / number of spikes
    return -math.pi / 2 + share * 2 * math.pi      # a full circle in radians

assert abs(spike_angle(1912) + math.pi / 2) < 1e-9
assert abs(spike_angle(1913) - spike_angle(1912) - 2 * math.pi / N) < 1e-9

# 3b. Spike length: L_MIN, plus a share of L_MAX in proportion to the median rate.
def spike_length(median_rate):
    return L_MIN + L_MAX * (median_rate / MED_MAX)     # this rate compared with the biggest

assert spike_length(0) == L_MIN and abs(spike_length(MED_MAX) - (L_MIN + L_MAX)) < 1e-9

# 3c. The point at distance r from the virus centre, at angle a.
def polar(r, a):
    return (CX + r * math.cos(a), CY + r * math.sin(a))

assert polar(10, 0) == (CX + 10, CY)

# 3d. The click target for one year: an invisible wedge, four corners, from radius R out to R + L_MIN + L_MAX,
#     half a step each side of the spike. Order matters: inner left, outer left, outer right, inner right.
def wedge(year):
    a, half = spike_angle(year), math.pi / N
    outer = R + L_MIN + L_MAX
    return [polar(R, a - half), polar(outer, a - half), polar(outer, a + half), polar(R, a + half)]

assert len(set(wedge(1950))) == 4

# 3e. Trellis: the top-left corner of panel i. Fill across, then down, COLS to a row.
def panel_xy(i):
    col, row = i % COLS, i // COLS
    return (WALL_LEFT + col * PANEL_W, WALL_TOP + row * PANEL_H)

assert panel_xy(0) == (WALL_LEFT, WALL_TOP)
assert panel_xy(COLS + 1) == (WALL_LEFT + PANEL_W, WALL_TOP + PANEL_H)

# 3f. One point of a state's curve. x: 1912 at the panel's left, 2022 PLOT_W to the right.
#     y: rate 0 sits PLOT_H below the panel's top; RATE_MAX reaches the top. Same scale in every panel.
def point_xy(year, rate, i):
    left, top = panel_xy(i)
    across = (year - 1912) / (2022 - 1912)          # 0 at 1912, 1 at 2022
    up = rate / RATE_MAX                        # 0 to 1, same for every state
    return (left + across * PLOT_W, top + PLOT_H - up * PLOT_H)

assert point_xy(1912, 0, 0) == (WALL_LEFT, WALL_TOP + PLOT_H)
assert abs(point_xy(2022, RATE_MAX, 0)[0] - (WALL_LEFT + PLOT_W)) < 1e-9
assert abs(point_xy(1912, RATE_MAX, 0)[1] - WALL_TOP) < 1e-9

# 3g. When is the white dot drawn? Only for the clicked year: `when` is "lit", `place` is that year as text,
#     and it is not clickable.
def mark_tags(year):
    return dict(when="lit", place=str(year), click="none")

assert mark_tags(1950) == {"when": "lit", "place": "1950", "click": "none"}

# 4. Draw --------------------------------------------------------------------
assert TITLE != "___", "write TITLE first"
assert title_font.width(TITLE, 54) <= W - 80, "title too wide"

GROUND, VIRUS, COIL = "0D1020", "FF5D73", "FFC2A1"
SYR = nudge(COIL, 1)                               # syringe and vial, dark view
INK, MUTED, DIM, LIT = "F2EFE6", "8B8FA8", "353A55", "FFFFFF"
STACK = [("ground", GROUND), ("wedge", nudge(GROUND, 1)), ("reset", nudge(GROUND, 2)), ("ring", nudge(VIRUS, 1)),
         ("spike", VIRUS), ("lit", LIT), ("coil", COIL), ("dim", DIM), ("dot", nudge(VIRUS, 2)), ("mark", nudge(LIT, -1)),
         ("ink", INK), ("muted", MUTED), ("syringe", SYR)]
# The first view (p.Year = 0) is light: a paper ground, then light-view copies drawn over the dark ones.
PAPER, P_VIRUS, P_COIL, P_INK, P_MUTED, P_SYR = nudge(INK, 1), "C4213F", "B4552F", "16182B", "55596E", nudge("B4552F", 1)
STACK += [("paper", PAPER), ("p_wedge", nudge(INK, 2)), ("p_reset", nudge(INK, 3)), ("p_syringe", P_SYR),
          ("p_ring", nudge(P_VIRUS, 1)), ("p_spike", P_VIRUS), ("p_coil", P_COIL), ("p_ink", P_INK), ("p_muted", P_MUTED)]
HEX = dict(STACK)
for ink in (INK, MUTED):
    assert contrast(ink, GROUND) >= 4.5, f"{ink} is too faint"
assert contrast(DIM, GROUND) >= 1.3 and contrast(SYR, GROUND) >= 1.3
for ink in (P_INK, P_MUTED):
    assert contrast(ink, PAPER) >= 4.5, f"{ink} is too faint on paper"
assert contrast(P_VIRUS, PAPER) >= 3 and contrast(P_SYR, PAPER) >= 1.3

canvas = Canvas({"ground", "virus", "wall", "text"})
canvas.rect("ground", 0, 0, W, H_PX, "ground", color=HEX["ground"])

for r in years.to_dict("records"):
    y, a = int(r["year"]), spike_angle(int(r["year"]))
    pts = wedge(y)
    canvas.line(f"wedge:{y}", [p[0] for p in pts], [p[1] for p in pts], "virus", color=HEX["wedge"], click=str(y))
    base, tip = polar(R - 3, a), polar(R + spike_length(r["median_rate"]), a)
    canvas.bar(f"spike:{y}", *base, *tip, 4, "virus", color=HEX["spike"], click=str(y))
    canvas.disc(f"knob:{y}", *tip, 3.6, "virus", n=10, color=HEX["spike"], click=str(y))
    lit = dict(color=HEX["lit"], when="lit", place=str(y), click=str(y))
    canvas.bar(f"litbar:{y}", *base, *tip, 4, "virus", **lit)
    canvas.disc(f"litknob:{y}", *tip, 5, "virus", n=12, **lit)

canvas.disc("reset", CX, CY, R - 14, "virus", n=60, color=HEX["reset"], click="0")
canvas.arc_band("ring", CX, CY, R - 6, R - 6, 0, 360, 10, "virus", n=120, color=HEX["ring"])


def spiral(offset, steps=500):
    out = []
    for k in range(steps + 1):
        t = k / steps
        r = 4 + 76 * t + 2 * math.sin(t * 260) * t + offset
        out.append(polar(r, t * 2 * math.pi * 5))
    return out


coil = spiral(1.3) + spiral(-1.3)[::-1]
canvas.line("coil", [p[0] for p in coil], [p[1] for p in coil], "virus", color=HEX["coil"], click="0")
for y in (1912, 1935, 1963, 1990):
    x, yy = polar(R - 27, spike_angle(y))
    canvas.glyph_rows(body, f"ring{y}", str(y), x, yy + 5, 15, "text", align="center", color=HEX["ink"])

# Line-art syringe and vial under the virus. Clicking it counts as clicking 1963.
ghost = dict(color=HEX["syringe"], click="1963")


# (x0, y0, x1, y1, corner radius): needle, hub, barrel, flange, rod, thumb dot; then the vial
VAX = [(565,606,567,628,0), (562,628,570,634,0), (555,634,577,637,0), (555,637,558,684,0), (574,637,577,684,0),
       (555,684,577,687,0), (547,687,585,691,2), (564,691,568,702,0), (560,700,572,712,6),
       (608,640,634,647,3), (613,647,616,658,0), (626,647,629,658,0), (601,658,616,661,0), (626,658,641,661,0),
       (601,661,604,702,0), (638,661,641,702,0), (601,702,641,705,0)]
DOTS = [(x, y, 3) for x in (562, 570) for y in (658, 668, 677)]       # liquid
DOTS += [(611,682,3), (621,680,4), (631,683,2), (611,693,4), (621,694,3), (631,693,4)]
VAX += [(x-r, y-r, x+r, y+r, r) for x, y, r in DOTS]
for i, (x0, y0, x1, y1, r) in enumerate(VAX):
    if r:
        canvas.round_rect(f"vax:{i}", x0, y0, x1, y1, r, "virus", **ghost)
    else:
        canvas.rect(f"vax:{i}", x0, y0, x1, y1, "virus", **ghost)
canvas.glyph_rows(body, "vaccine", "1963 vaccine", 538, 668, 17, "text", align="right", color=HEX["muted"])

show = dict(when="selected", place="1912", click="none")     # the whole trellis, after any click
for i, state in enumerate(STATES):
    d = wall[wall.state == state].sort_values("year")
    rate = dict(zip(d.year.astype(int), d.case_rate))
    first, last = min(rate), max(rate)
    curve = [point_xy(y, rate.get(y, 0), i) for y in range(first, last + 1)]
    pts = [point_xy(first, 0, i)] + curve + [point_xy(last, 0, i)]
    canvas.line(f"area:{state}", [p[0] for p in pts], [p[1] for p in pts], "wall", color=HEX["dot"], **show)
    canvas.bar(f"base:{state}", *point_xy(first, 0, i), *point_xy(2022, 0, i), 1, "wall", color=HEX["dim"], **show)
    canvas.bar(f"v63:{state}", *point_xy(1963, 0, i), *point_xy(1963, RATE_MAX, i), 1, "wall",
               color=HEX["dim"], **show)
    canvas.glyph_rows(body, f"state{i}", state, panel_xy(i)[0], panel_xy(i)[1] + PLOT_H + 13, 11, "text",
                      color=HEX["muted"], **show)
    for y, v in rate.items():
        canvas.disc(f"mark:{state}:{y}", *point_xy(y, v, i), 3.5, "wall", n=8, color=HEX["mark"], **mark_tags(y))
canvas.glyph_rows(body, "scale", "Cases per 100,000, 1912 to 2022. Same scale in every panel. Line marks 1963.",
                  W / 2, 728, 15, "text", align="center", color=HEX["muted"], **show)

canvas.glyph_rows(title_font, "title", TITLE, W / 2, 80, 54, "text", align="center", color=HEX["ink"])
canvas.glyph_rows(body, "subtitle", SUBTITLE, W / 2, 114, 20, "text", align="center", color=HEX["muted"])
canvas.glyph_rows(body, "hint", HINT, W / 2, 728, 20, "text", align="center", color=HEX["p_ink"], when="idle")
fact = f"From 1962 to 1968, the median state's measles rate fell {HEAD['drop_pct']}%."
canvas.glyph_rows(title_font, "fact", fact, W / 2, 1010, 34, "text", align="center", color=HEX["p_ink"], when="idle")
# National CDC count, newer than the state file (ends 2022). Recheck the number and date before publishing.
canvas.glyph_rows(body, "now", "2026: 9,210 confirmed cases as of December 17 (CDC).", W / 2, 1060, 24, "text",
                  align="center", color=HEX["p_ink"], when="idle")
canvas.glyph_rows(body, "source", SOURCE_LINE, 30, H_PX - 14, 14, "text", color=HEX["muted"])
canvas.glyph_rows(body, "credit", CREDIT, W - 30, H_PX - 14, 14, "text", align="right", color=HEX["muted"])

# Year card, left of the virus: follows the clicked year
for r in years.to_dict("records"):
    y, m = int(r["year"]), r["median_rate"]
    tags = dict(when="lit", place=str(y), click="none")
    canvas.glyph_rows(title_font, f"cardyear{y}", str(y), 190, 390, 40, "text",
                      align="center", color=HEX["muted"], **tags)
    canvas.glyph_rows(title_font, f"cardrate{y}","0" if m == 0 else "<0.1" if m < 0.1 else f"{m:.1f}" if m < 10 else f"{m:.0f}", 190, 470, 72, "text",
                      align="center", color=HEX["ink"], **tags)
canvas.glyph_rows(body, "cardunit", "cases per 100,000, median state", 190, 500, 17, "text",
                  align="center", color=HEX["muted"], when="selected", place="1912", click="none")

# The light first view: paper over everything dark, then a recoloured copy of the virus and the fixed text.
# Only p.Year = 0 shows these, so a click flips the page to dark.
LIGHT = {HEX[d]: HEX[p] for d, p in [("wedge", "p_wedge"), ("reset", "p_reset"), ("syringe", "p_syringe"),
                                     ("ring", "p_ring"), ("spike", "p_spike"), ("coil", "p_coil"),
                                     ("ink", "p_ink"), ("muted", "p_muted")]}
fixed = [r for r in canvas.rows if r["when"] == "always" and r["layer"] in ("virus", "text")]
canvas.rect("paper", 0, 0, W, H_PX, "ground", color=HEX["paper"], when="idle")
canvas.rows.extend(dict(r, poly_id="light:" + r["poly_id"], color=LIGHT[r["color"]], when="idle") for r in fixed)

# 5. Check, preview, write ----------------------------------------------------
df = pd.DataFrame(canvas.rows)
KEYS = [str(y) for y in YEARS]
validate_canvas(df, layers={"ground", "virus", "wall", "text"}, whens=("always", "selected", "idle", "lit"),
                stack=STACK, W=W, H_PX=H_PX, row_budget=ROW_BUDGET, places_ok=KEYS, clicks_ok=KEYS + ["0"],
                selectable=["1912"], idle_layers={"ground", "virus", "text"})


def shown(year):
    """What the Show filter keeps at p.Year = year."""
    n = pd.to_numeric(df["place"], errors="coerce")
    keep = ((df["when"] == "always") | ((df["when"] == "idle") & (year == 0))
            | ((df["when"] == "selected") & (n <= year)) | ((df["when"] == "lit") & (n == year)))
    return df[keep].assign(when="always")


preview(HERE / "preview_base.png", shown(0), STACK, W, H_PX)
preview(HERE / "preview_1975.png", shown(1975), STACK, W, H_PX)
out = to_latlon(df, W, H_PX, DEG_PX)
write_canvas(out, STACK, OUT, WEEK, "wk52 Measles", order="z", expected_levels=len(STACK))
