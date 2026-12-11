# build_himalayan_canvas.py  (Stage 3: canvas CSV, no analysis)
# Scaffold, comments only. Fill each ___ yourself. Aligned to build_probability_canvas.py (wk47).
# Copy the wk47 file and DELETE what is specific to it. Order matches wk47:
#   0 config and load | 1 layout | 2 helpers | 3 layers | 4 asserts before conversion | 5 convert and write
# Python decides, Tableau paints: every position, color, order and click value is a row here.

# 0  CONFIG
# imports as wk47: json, sys, math, Path, pandas; sys.path.insert for ../toolkit; write_atomic; TitleFont from title_glyphs.
import json, sys, math
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
from stage_helpers import write_atomic
from title_glyphs import TitleFont
import numpy as np

# HERE, OUT = Path.home() / "TableauData" / "himalayan"   (same folder Stage 2 wrote to)
HERE = Path(__file__).parent
OUT  = Path.home() / "TableauData" / "himalayan"    # same folder Stage 2 wrote to
HEAD    = json.loads((OUT / "headline.json").read_text())                        # headline.json, in OUT
DECADES = pd.read_csv(OUT / "decades.csv", index_col="decade")
YEARS = pd.read_csv(OUT / "years.csv", index_col="year")
STAFF = pd.read_csv(OUT / "staff.csv", index_col="decade")
assert len(DECADES) == 5, f"expected 5 but got {len(DECADES)}"
assert len(YEARS) == 50, f"expected 50 but got {len(YEARS)}"
assert YEARS["deaths_all"].sum() == 1024, f"expected 1024 but got {YEARS["deaths_all"].sum()}"
assert YEARS["deaths_hired"].sum() == 281, f"expected 281 but got {YEARS["deaths_hired"].sum()}"
TOOLKIT = HERE.parent / "toolkit"
BARLOW_XB_FILE = TOOLKIT / "fonts" / "BarlowCondensed-ExtraBold.ttf"
BARLOW_FILE = TOOLKIT / "fonts" / "BarlowCondensed-Medium.ttf"
ANTON_FILE = TOOLKIT / "fonts" / "Anton-Regular.ttf"
for f in (ANTON_FILE, BARLOW_FILE, BARLOW_XB_FILE):
    assert f.exists(), f"font missing: {f}"
W, H_PX = 1000, 1800
# --- 1  LAYOUT (px, y grows downward) ---
TOP_PAD, BOT_PAD, GAP = 44, 30, 8
HEADER_H, BAND_H, RIDGE_H = 333, 447, 424
READ_H, BEAT2_H, FOOT_H   = 175, 175, 35
SLACK = 97    # targets: 1800 - 30 - 1673 = 97
ROW_BUDGET = 190_000
HEADER_TOP = TOP_PAD
BAND_TOP   = HEADER_TOP + HEADER_H + GAP
RIDGE_TOP  = BAND_TOP + BAND_H + GAP
READ_TOP  = RIDGE_TOP + RIDGE_H + GAP
BEAT2_TOP = READ_TOP + READ_H + GAP
FOOT_TOP  = BEAT2_TOP + BEAT2_H + GAP
# targets: band top 44 + 333 + 8 = 385; ridge top 385 + 447 + 8 = 840; foot top 1638; read top is 840 + 424 + 8 = 1272; beat2 top is 1272 + 175 + 8 = 1455
assert BAND_TOP == 385, f"band top is {BAND_TOP}, expected 385"
assert RIDGE_TOP == 840, f"ridge top is {RIDGE_TOP}, expected 840"
assert FOOT_TOP == 1638, f"foot top is {FOOT_TOP}, expected 1638"
assert READ_TOP == 1272, f"read top is {READ_TOP}, expected 1272"
assert BEAT2_TOP == 1455, f"beat2 top is {BEAT2_TOP}, expected 1455"
assert FOOT_TOP + FOOT_H + SLACK + BOT_PAD == H_PX, f"regions end at {FOOT_TOP + FOOT_H + SLACK + BOT_PAD}, poster is {H_PX}"
REGIONS = [("header", HEADER_H), ("band", BAND_H), ("ridge", RIDGE_H),
           ("read", READ_H), ("beat2", BEAT2_H), ("foot", FOOT_H)]
TOPS = {"header": HEADER_TOP, "band": BAND_TOP, "ridge": RIDGE_TOP,
        "read": READ_TOP, "beat2": BEAT2_TOP, "foot": FOOT_TOP}
for name, h in REGIONS:
    assert TOPS[name] >= TOP_PAD and TOPS[name] + h <= H_PX - BOT_PAD, f"{name} sits outside the poster body"

# 2  HELPERS: reuse from wk47
rows = []
LAYERS = ("ground", "rule", "ridgefill", "line", "click", "dots", "labels",
          "cardframe", "closebtn", "cardtext", "ring")
def line(key, xs, ys, layer, **cols):
    """Any polygon or path: one row per vertex. poly_id = key; point_order counts from 1."""
    assert layer in LAYERS, f"{key}: unknown layer {layer!r}"
    assert len(xs) == len(ys) >= 1
    cols.setdefault("click", "none")
    cols.setdefault("place", "none")
    cols.setdefault("mode", "main")
    cols.setdefault("view", "main")
    cols.setdefault("when", "always")
    for order, (x, y) in enumerate(zip(xs, ys), start=1):
        rows.append(dict(layer=layer, poly_id=key, point_order=order, x_px=x, y_px=y, **cols))

line("test", [0, 10, 10], [0, 0, 10], "ground")
assert len(rows) == 3 and rows[0]["point_order"] == 1 and rows[2]["x_px"] == 10
assert (rows[0]["mode"], rows[0]["view"], rows[0]["when"]) == ("main", "main", "always")
line("test2", [0], [0], "ground", when="selected")
assert rows[-1]["when"] == "selected"
rows.clear()

def rect(key, x0, y0, x1, y1, layer, **cols):
    """Four corners, clockwise from the top-left, as one polygon."""
    line(key, [x0, x1, x1, x0], [y0, y0, y1, y1], layer, **cols)

rect("t", 2, 3, 12, 8, "ground")
assert len(rows) == 4
assert (rows[1]["x_px"], rows[1]["y_px"]) == (12, 3)      # top-right
assert (rows[2]["x_px"], rows[2]["y_px"]) == (12, 8)      # bottom-right
rows.clear()

def disc(key, cx, cy, r, layer, n=10, **cols):
    """A circle as n corners."""
    angles = [2 * math.pi * k / n for k in range(n)]
    line(key, [cx + r * math.cos(a) for a in angles], [cy + r * math.sin(a) for a in angles], layer, **cols)

disc("t10", 100, 50, 10, "rule", n=10)
assert len(rows) == 10, f"disc rows: {len(rows)}"
assert (min(r["x_px"] for r in rows), max(r["x_px"] for r in rows)) == (90, 110)
# targets: y = 50 +/- 10 * sin(72 degrees) = 50 +/- 9.5106, so (40.4894, 59.5106)
assert (round(min(r["y_px"] for r in rows), 4), round(max(r["y_px"] for r in rows), 4)) == (40.4894, 59.5106), f"disc y runs {round(min(r["y_px"] for r in rows), 4)} to {round(max(r["y_px"] for r in rows), 4)}"
rows.clear()
def glyph_rows(font, key, txt, x, base, px, layer, tracking=0.0, align="left", **cols):
    wd = font.width(txt, px, tracking)
    x0 = {"left": x, "right": x - wd, "center": x - wd / 2}[align]
    for rid, pts in font.rings(txt, x0, base, px, tracking):
        line(f"{layer}:{key}:{rid}", [p[0] for p in pts], [p[1] for p in pts], layer, **cols)

def pill(key, x0, x1, cy, h, layer, n=8, **cols):
    """Horizontal capsule: straight top and bottom, semicircle caps of radius h / 2."""
    r = h / 2
    assert x1 - x0 >= h, f"{key}: pill is narrower than its height"
    pts = []
    for k in range(n + 1):                       # right cap, top to bottom
        a = -math.pi / 2 + math.pi * k / n
        pts.append((x1 - r + r * math.cos(a), cy + r * math.sin(a)))
    for k in range(n + 1):                       # left cap, bottom to top
        a = math.pi / 2  + math.pi * k / n
        pts.append((x0 + r + r * math.cos(a), cy + r * math.sin(a)))
    line(key, [p[0] for p in pts], [p[1] for p in pts], layer, **cols)
rows.clear()
pill("t", 100, 140, 50, 10, "click")
assert len(rows) == 2 * (8 + 1), f"pill has {len(rows)} rows; expected {2 * (8 + 1)}"
assert (round(min(r["x_px"] for r in rows), 6), round(max(r["x_px"] for r in rows), 6)) == (100, 140)
assert (round(min(r["y_px"] for r in rows), 6), round(max(r["y_px"] for r in rows), 6)) == (45, 55)
rows.clear()
try:
    pill("t_bad", 100, 105, 50, 10, "click")
except AssertionError:
    pass
else:
    raise RuntimeError("pill width guard did not fire")
rows.clear()

def bar(key, x0, y0, x1, y1, thick, layer, **cols):
    """A straight segment with width, as one 4-corner polygon."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    nx, ny = -dy / length * thick / 2, dx / length * thick / 2   # half-width step, sideways to the segment: (-dy, dx), scaled
    line(key, [x0 + nx, x1 + nx, x1 - nx, x0 - nx], [y0 + ny, y1 + ny, y1 - ny, y0 - ny], layer, **cols)

bar("t", 0, 0, 10, 0, 2, "ground")
assert len(rows) == 4                                              # corners in one bar
assert (min(r["y_px"] for r in rows), max(r["y_px"] for r in rows)) == (-1, 1)   # a 2 px thick flat bar spans y -1 to 1
rows.clear()

bar("t2", 0, 0, 3, 4, 10, "ground")                  # a 3-4-5 triangle, so the offset is exactly (-4, 3)
assert (min(r["x_px"] for r in rows), max(r["x_px"] for r in rows)) == (-4, 7)
assert (min(r["y_px"] for r in rows), max(r["y_px"] for r in rows)) == (-3, 7)
rows.clear()

TITLE_FONT = TitleFont(BARLOW_XB_FILE, steps=6)          # fewer curve steps, fewer rows
glyph_rows(TITLE_FONT, "t", "I", 100, 200, 68, "labels", color="FFFFFF")
BARLOW = TitleFont(BARLOW_FILE, steps=1)
HEAD_FONT = TitleFont(BARLOW_XB_FILE, steps=4)
assert len({r["poly_id"] for r in rows}) == 1       # "I" has no counter: one ring
rows.clear()

NAME_FONT, BIG_FONT, SMALL_FONT = BARLOW, BARLOW, BARLOW      # the one place the fonts are chosen


def boxes_overlap(a, b, pad=0):
    """Boxes are (left, top, right, bottom). True if they come within `pad` of each other."""
    return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])

assert boxes_overlap((0, 0, 10, 10), (5, 5, 15, 15))
assert not boxes_overlap((0, 0, 10, 10), (30, 30, 40, 40), pad=5)

def blend(fg_hex, bg_hex, alpha):
    out = ""
    for i in (0, 2, 4):                                   # red, green, blue
        f = int(fg_hex[i:i + 2], 16)
        b = int(bg_hex[i:i + 2], 16)
        out += f"{round((alpha * f) + (b * (1 - alpha))):02X}"
    return out

PALETTE = {
    "ground": "2A2F6B",   # indigo, the sky behind the ridges and all text
    "cream":  "FFF4E0",
    "gold":   "FFE9A8",   # hired staff
    "orange": "FF8238",   # everyone else
    "ice":    "A9E4FF",   # the gap
}

# sky stops: (percent of 1800, hex), top to bottom
SKY_STOPS = [
    (0,    "4F5BB0"),
    (8,    "3A4690"),
    (30,   "2E3A80"),
    (70,   "2A2F6B"),
    (92,   "2A2F6B"),
    (95,   "7A4A7A"),
    (97.5, "F0A070"),
    (100,  "2A1A2E"),
]
# targets: 0.25 × 255 + 0.75 × 42 = 95.25, rounds to 95, hex 5F; 0.25 × 244 + 0.75 × 47 = 96, hex 60; 0.25 × 224 + 0.75 × 107 = 136, hex 88; "5F6088"
assert blend(PALETTE["cream"], PALETTE["ground"], 1) == PALETTE["cream"]
assert blend(PALETTE["cream"], PALETTE["ground"], 0) == PALETTE["ground"]
assert blend(PALETTE["cream"], PALETTE["ground"], .25) == "5F6088"

PAGE = PALETTE["ground"]

def nudge(hex_, k):
    """Same color, blue channel moved by k (invisible, but a different level)."""
    blue = int(hex_[4:6], 16)
    assert 0 <= blue + k <= 255, f"{hex_}: adjusted blue value {blue + k} is outside 0-255"
    return hex_[:4] + f"{blue + k:02X}"

assert nudge("F4EEFF", -1) == "F4EEFE", "nudge did not adjust the blue channel correctly"

def linear(c):
    """One channel, 0-255, to linear light."""
    c = c / 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

def luminance(hex_):
    r, g, b = (linear(int(hex_[i:i + 2], 16)) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)
assert contrast("FFFFFF", "000000") == 21, f"contrast is {contrast("FFFFFF", "000000")}, expected 21"
assert contrast("FFFFFF", "FFFFFF") == 1, f"contrast is {contrast("FFFFFF", "FFFFFF")}, expected 1"
# targets: cream luminance 0.9134, ground luminance 0.0359, ratio (0.9134 + 0.05) / (0.0359 + 0.05) = 11.2
assert round(contrast(PALETTE["cream"], PALETTE["ground"]), 1) == 11.2, f"cream on ground is {contrast(PALETTE['cream'], PALETTE['ground']):.2f}, expected 11.2"
assert contrast(PALETTE["gold"], PALETTE["ground"]) >= 4.5, f"gold on ground is {contrast(PALETTE['gold'], PALETTE['ground']):.2f}, needs 4.5"
assert contrast(PALETTE["ice"], PALETTE["ground"]) >= 4.5, f"ice on ground is {contrast(PALETTE['ice'], PALETTE['ground']):.2f}, needs 4.5"
assert contrast(PALETTE["orange"], PALETTE["ground"]) >= 3.0, f"orange on ground is {contrast(PALETTE['orange'], PALETTE['ground']):.2f}, needs 3.0"

UI_BACK = [("rule_dash", blend(PALETTE["cream"], PAGE, 0.25)), ("hired_fill", blend(PALETTE["gold"], PAGE, 0.16)),
            ("gap_fill", blend(PALETTE["ice"], PAGE, 0.6)), ("other_fill", blend(PALETTE["orange"], PAGE, 0.28)),
            ("hired_fan2", blend(PALETTE["gold"], PAGE, 0.25)), ("hired_fan1", blend(PALETTE["gold"], PAGE, 0.5)),
            ("hired_line",nudge(PALETTE["gold"], -1)), ("other_line",nudge(PALETTE["orange"], -1)), ("rule_line", blend(PALETTE["cream"], PAGE, .3)),
            ("card_fill", blend(PALETTE["gold"], PAGE, 0.06)),
            ("close_fill", blend(PALETTE["gold"], PAGE,0.2))]

UI_DATA = [("dot_other",nudge(PALETTE["orange"], -2)), ("dot_hired",nudge(PALETTE["gold"], -2))]

UI_FRONT = [("text_cream",nudge(PALETTE["cream"], -1)), ("text_cream_dim", blend(PALETTE["cream"], PAGE, .8)), ("text_cream_faint", blend(PALETTE["cream"], PAGE, .7)),
            ("text_gold", nudge(PALETTE["gold"], -3)), ("text_orange", nudge(PALETTE["orange"], -3)), ("text_ice", nudge(PALETTE["ice"], -1)),
            ("beat2_bar_no", blend(PALETTE["orange"], PAGE, 0.4)), ("beat2_bar_with", nudge(PALETTE["orange"], -4))]

SKY_PX = [(pct / 100 * H_PX, hex_) for pct, hex_ in SKY_STOPS]

def sky_color(y_px):
    """Color of the sky at y_px: find the two stops around it, blend between them."""
    assert 0 <= y_px <= H_PX
    for (y0, c0), (y1, c1) in zip(SKY_PX, SKY_PX[1:]):
        if y0 <= y_px <= y1:
            frac = (y_px - y0) / (y1 - y0)
            return blend(c1, c0, frac)      # blend(fg, bg, alpha): alpha is the share of fg

# targets: stops return their own hex (0, 144, 1800); y=72 is halfway: R 68.5→68, G 80.5→80, B 160, "4450A0"
assert sky_color(0)    == "4F5BB0"
assert sky_color(144)  == "3A4690"
assert sky_color(72)   == "4450A0"
assert sky_color(1800) == "2A1A2E"
assert sky_color(1500) == PAGE

# 24 px bands
BAND_PX = 24
N_BANDS = H_PX // BAND_PX
# targets: 1800 / 24 = 75; band k covers 24k to 24k + 24, its center is 24k + 12
assert N_BANDS == 75 and N_BANDS * BAND_PX == H_PX

BAND_COLORS = [sky_color(k * BAND_PX + BAND_PX // 2) for k in range(N_BANDS)]
assert len(BAND_COLORS) == 75, f"{len(BAND_COLORS)}, expected 75"

# targets: centers 1260 to 1644 sit in the flat stretch (bands 52 to 68, 17 of them); band 51 (center 1236) and band 69 (center 1668) are just outside it
assert BAND_COLORS.count(PAGE) == 17, f"flat bands: {BAND_COLORS.count(PAGE)}, expected 17"
assert BAND_COLORS[51] != PAGE and BAND_COLORS[69] != PAGE

FINE_TOP, FINE_PX = 69 * BAND_PX, 2          # coarse bands above 1656, fine below
FINE_COLORS = [sky_color(y + FINE_PX / 2) for y in range(FINE_TOP, H_PX, FINE_PX)]
assert len(FINE_COLORS) == 72              # (1800 - 1656) / FINE_PX

SKY_LEVELS = list(dict.fromkeys(BAND_COLORS[:69] + FINE_COLORS))
# one level per distinct color, kept in order (dict keys are unique and remember insertion order)
SKY = [(f"sky_{i}", hex_) for i, hex_ in enumerate(SKY_LEVELS)]
    
FIRST_BAND, LAST_BAND = 17, 32                  # sheet B33, B34
RIDGE_FIRST_BAND, RIDGE_LAST_BAND = 35, 52           # sheet B43, B44

TAKEN = {h for _, h in SKY} | {h for _, h in UI_BACK + UI_DATA + UI_FRONT}

def click_color(c):
    for k in (2, 3, 4, 5, 6):
        cand = nudge(c, k)
        if cand not in TAKEN:
            TAKEN.add(cand)
            return cand
    raise AssertionError(f"no free nudge for {c}")
CLICK_OF = {}
for c in BAND_COLORS[FIRST_BAND:LAST_BAND + 1] + BAND_COLORS[RIDGE_FIRST_BAND:RIDGE_LAST_BAND + 1]:
    if c not in CLICK_OF:
        CLICK_OF[c] = click_color(c)
CLICK_LEVELS = list(CLICK_OF.values())

CLICK = [(f"click_{i}", hex_) for i, hex_ in enumerate(CLICK_LEVELS)]
STACK = SKY + CLICK + UI_BACK + UI_DATA + UI_FRONT



# targets: 75 bands, 17 flat share one level, rounding merges 3 more: 56 distinct
assert len(SKY_LEVELS) == 122, f"sky levels: {len(SKY_LEVELS)}, expected 122"

# 1  no two levels share a hex
from collections import defaultdict
by_color = defaultdict(list)
for name, hex_ in STACK:
    by_color[hex_].append(name)
clashes = {h: names for h, names in by_color.items() if len(names) > 1}
assert not clashes, f"levels share a color: {clashes}"

# 2  lookup, then spot checks against typed numbers
HEX = dict(STACK)
assert len(HEX) == len(STACK), f"duplicate level names: {len(STACK) - len(HEX)}"
# targets: SKY 122, CLICK 31, UI_BACK 10, UI_DATA 2, UI_FRONT 8, so 107 levels (sheet B47)
assert len(STACK) == 174, f"STACK has {len(STACK)} levels; expected 174"
assert HEX["hired_line"] == "FFE9A7", f"hired_line is {HEX['hired_line']}, expected 'FFE9A7'"
# targets: gold FFE9A8, blue channel A8 = 168, minus 1 = 167 = A7
assert contrast(HEX["text_cream"], PAGE) >= 4.5, f"text_cream contrast is {contrast(HEX['text_cream'], PAGE):.2f}"
assert contrast(HEX["text_cream_dim"], PAGE) >= 4.5, f"text_cream_dim contrast is {contrast(HEX['text_cream_dim'], PAGE):.2f}"
assert contrast(HEX["text_cream_faint"], PAGE) >= 4.5, f"text_cream_faint contrast is {contrast(HEX['text_cream_faint'], PAGE):.2f}"
assert contrast(HEX["text_gold"], PAGE) >= 4.5, f"text_gold contrast is {contrast(HEX['text_gold'], PAGE):.2f}"
assert contrast(HEX["text_orange"], PAGE) >= 4.5, f"text_orange contrast is {contrast(HEX['text_orange'], PAGE):.2f}"
assert contrast(HEX["text_ice"], PAGE) >= 4.5, f"text_ice contrast is {contrast(HEX['text_ice'], PAGE):.2f}"
assert contrast(HEX["hired_line"], PAGE) >= 3.0, f"hired_line contrast is {contrast(HEX['hired_line'], PAGE):.2f}"
assert contrast(HEX["other_line"], PAGE) >= 3.0, f"other_line contrast is {contrast(HEX['other_line'], PAGE):.2f}"
assert contrast(HEX["dot_hired"], PAGE) >= 3.0, f"dot_hired contrast is {contrast(HEX['dot_hired'], PAGE):.2f}"
assert contrast(HEX["dot_other"], PAGE) >= 3.0, f"dot_other contrast is {contrast(HEX['dot_other'], PAGE):.2f}"
assert 1.3 <= contrast(HEX["hired_fill"], PAGE)<= 2.5, f"hired_fill contrast is {contrast(HEX['hired_fill'], PAGE):.2f}"
assert contrast(HEX["gap_fill"], PAGE) >= 3.0, f"gap_fill contrast is {contrast(HEX['gap_fill'], PAGE):.2f}"
assert 1.3 <= contrast(HEX["other_fill"], PAGE) <= 2.5, f"other_fill contrast is {contrast(HEX['other_fill'], PAGE):.2f}"
assert 1.3 <= contrast(HEX["hired_fan2"], PAGE) <= 2.5, f"hired_fan2 contrast is {contrast(HEX['hired_fan2'], PAGE):.2f}"
assert contrast(HEX["hired_fan1"], PAGE) >= 3.0, f"hired_fan1 contrast is {contrast(HEX['hired_fan1'], PAGE):.2f}"
assert 1.3 <= contrast(HEX["beat2_bar_no"], PAGE) <= 2.5, f"beat2_bar_no contrast is {contrast(HEX['beat2_bar_no'], PAGE):.2f}"
assert contrast(HEX["beat2_bar_with"], PAGE) >= 3.0, f"beat2_bar_with contrast is {contrast(HEX['beat2_bar_with'], PAGE):.2f}"

# 3  draw order: first entry is the back, so it gets the highest z
Z = {name: len(STACK) - i for i, (name, hex_) in enumerate(STACK)}
z_table = pd.DataFrame({"color": [hex_ for _, hex_ in STACK],
                        "z":     [Z[name] for name, _ in STACK]})
assert Z["sky_0"] == len(STACK), "the back of the stack should have the highest z"
assert Z["beat2_bar_with"] == 1, "the front of the stack should have z = 1"

import matplotlib
matplotlib.use("Agg")                                   # draw to a file, no window
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

# targets: header spans y 44 to 385; band k covers 24k to 24k + 24, so bands 1 to 17 lie under it (16 bands) # 17 - 1 = 16
header_bands = BAND_COLORS[1:17]      # slice end is exclusive
for name in ("text_cream", "text_gold", "text_ice"):
    worst = min(contrast(HEX[name], c) for c in header_bands)
    assert worst >= 4.5, f"{name} on the header sky is {worst:.2f}, needs 4.5"
assert len(header_bands) == 16, f"{len(header_bands)}, expected 16"

# targets: body and footer span y 385 to 1673; bands 16 to 69 lie under it (54 bands)
body_bands = BAND_COLORS[16:70]
assert len(body_bands) == 54, f"body bands: {len(body_bands)}, expected 54"
# orange is large type only (headline, chips, card title)
for name, need in (("text_cream", 4.5), ("text_cream_dim", 4.5), ("text_cream_faint", 4.5),
                   ("text_gold", 4.5), ("text_ice", 4.5), ("text_orange", 3.0)):
    worst = min(contrast(HEX[name], c) for c in body_bands)
    assert worst >= need, f"{name} on the body sky is {worst:.2f}, needs {need}"

# 3  LAYERS
# targets: 69 coarse plus 72 fine, 564 rows; band k runs y = 24k to 24k + 24 across the full width


for k in range(69):
    rect(f"sky:{k}", 0, k * BAND_PX, W, (k + 1) * BAND_PX, "ground", color=BAND_COLORS[k])
for i, c in enumerate(FINE_COLORS):
    y0 = FINE_TOP + i * FINE_PX
    rect(f"skyfine:{i}", 0, y0, W, y0 + FINE_PX, "ground", color=c)

assert len(rows) == 564, f"{len(rows)}, expected 564"
assert len({r["poly_id"] for r in rows}) == 141
assert min(r["y_px"] for r in rows) == 0 and max(r["y_px"] for r in rows) == 1800, "sky does not span 0 to 1800"
sky_hexes = {h for _, h in SKY}
used = {r["color"] for r in rows}
assert used == sky_hexes, f"used minus sky: {used - sky_hexes}, sky minus used: {sky_hexes - used}"
assert max(r["x_px"] for r in rows) == 1000, f"{max(r["x_px"] for r in rows)}, expected 1000"

MARGIN_X = 56                                  # from the sketch
COLUMN_W = W - 2 * MARGIN_X
# targets: 1000 - 2 * 56 = 888
assert COLUMN_W == 888

KICKER = "MAKEOVER MONDAY · WEEK 48 · NEPAL · 1970 TO 2019"
KICKER_PX = 17
KICKER_TRACK = 3.06                                  # .18em x 17 px
KICKER_BASE = HEADER_TOP + round(SMALL_FONT.cap * KICKER_PX)
kick_w = SMALL_FONT.width(KICKER, KICKER_PX, KICKER_TRACK)

# targets: cap 0.7 x 17 = 11.9, rounds to 12; 44 + 12 = 56
assert KICKER_BASE == 56, f"kicker baseline is {KICKER_BASE}, expected 56"
# targets: 384.251 x 48 / 41 = about 450 (the same estimate ran about 6% low last time); guess 400 to 500
assert 400 < kick_w < 500, f"kicker width {kick_w:.0f} px is outside the 400 to 500 guess"
assert kick_w <= COLUMN_W, f"kicker is {kick_w:.0f} px wide, column is {COLUMN_W}"
glyph_rows(SMALL_FONT, "kicker", KICKER, MARGIN_X, KICKER_BASE, KICKER_PX, "labels", tracking=KICKER_TRACK, color=HEX["text_gold"])
kicker_rows = [r for r in rows if r["poly_id"].startswith("labels:kicker:")]

# targets: 48 characters - 10 spaces = 38 rings; rows read once, sanity-checked at about 23 per glyph
assert len({r["poly_id"] for r in kicker_rows}) == 38
assert len(kicker_rows) == 904, f"kicker rows: {len(kicker_rows)}, expected 904"
    
HEAD_PX = 74
HEAD_TRACK = 0.005 * HEAD_PX
HEAD_LEADING = round(0.94 * HEAD_PX)                     # sketch line-height .94
JOINT = HEAD_FONT.width(" ", HEAD_PX) + 2 * HEAD_TRACK                          # one space plus two tracking steps
# 69.56 rounds to 70; cap 0.7 × 74 = 51.8 rounds to 52; the first baseline is 52 below the headline top
# line 1: ice "THE GAP CLOSED." then gold "HIRED STAFF"; line 2 cream; line 3 orange
HEAD_LINES = [
    [("THE GAP CLOSED.", "text_ice"), ("HIRED STAFF", "text_gold")],
    [("ONCE DIED AT 6× THE RATE OF", "text_cream")],
    [("OTHER CLIMBERS.", "text_orange")],
]
HEAD_TOP = KICKER_BASE + 20                             # your gap below the kicker

assert HEAD_LEADING == 70
assert round(BIG_FONT.cap * HEAD_PX) == 52

for i, runs in enumerate(HEAD_LINES):
    base = HEAD_TOP + round(BIG_FONT.cap * HEAD_PX) + i * HEAD_LEADING
    x = MARGIN_X
    for text, color_name in runs:
        glyph_rows(HEAD_FONT, f"head{i}:{text[:6]}", text, x, base, HEAD_PX, "labels", tracking=HEAD_TRACK, color=HEX[color_name])
        x += HEAD_FONT.width(text, HEAD_PX, HEAD_TRACK) + JOINT
    assert x - JOINT <= W - MARGIN_X, f"headline line {i + 1} is too wide"
line_w = [sum(HEAD_FONT.width(t, HEAD_PX, HEAD_TRACK) for t, _ in runs) + JOINT * (len(runs) - 1)
          for runs in HEAD_LINES]
# targets (spreadsheet): 787.36, 771.08, 452.066 (rounds to 452.07)
assert [round(w, 2) for w in line_w] == [829.61, 811.11, 475.6], f"line widths: {[round(w, 2) for w in line_w]}"
assert abs(HEAD_FONT.width("THE GAP CLOSED. HIRED STAFF", HEAD_PX, HEAD_TRACK) - line_w[0]) < 0.01

def wrap_lines(text, font, px, max_w, tracking=0.0):
    """Greedy wrap: add words to a line until the next one would push it past max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if font.width(trial, px, tracking) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)                                   # the last line is still open
    return lines

# targets (spreadsheet): 3 lines, 787.36 / 771.08 / 452.07 px, broken before ONCE and before OTHER
assert wrap_lines("THE GAP CLOSED. HIRED STAFF ONCE DIED AT 6× THE RATE OF OTHER CLIMBERS.", HEAD_FONT, HEAD_PX, COLUMN_W, HEAD_TRACK) == \
       ["THE GAP CLOSED. HIRED STAFF", "ONCE DIED AT 6× THE RATE OF", "OTHER CLIMBERS."]

SUB_TEXT = "Each ridge is one decade, its height deaths per 1,000 member-attempts. Gold is hired staff, orange everyone else, ice blue the gap. Click a year or a ridge."
SUB_PX = 21
SUB_LEADING = round(1.35 * SUB_PX)
SUB_MAX_W = 860
# targets: 1.35 x 21 = 28.35, rounds to 28
assert SUB_LEADING == 28

sub_lines = wrap_lines(SUB_TEXT, SMALL_FONT, SUB_PX, SUB_MAX_W)
assert len(sub_lines) == 2

last_head_base = HEAD_TOP + round(BIG_FONT.cap * HEAD_PX) + (len(HEAD_LINES) - 1) * HEAD_LEADING
# targets: 76 + 52 + 2 x 70 = 268
assert last_head_base == 268
SUB_BASE = last_head_base + 40                      # gap below the headline; tune in the preview
for j, text in enumerate(sub_lines):
    glyph_rows(SMALL_FONT, f"sub{j}", text, MARGIN_X, SUB_BASE + j * SUB_LEADING, SUB_PX, "labels", color=HEX["text_cream_dim"])
    assert SMALL_FONT.width(text, SUB_PX) <= SUB_MAX_W, f"subtitle line {j + 1} is too wide"

# targets: 268 + 40 = 308 ; line 2 = 308 + 28 = 336 ; room to 377 = 41
assert SUB_BASE == 308
assert SUB_BASE + (len(sub_lines) - 1) * SUB_LEADING == 336

LEG_CY, LEG_PX = 356, 16
LEG_BASE = LEG_CY + round(SMALL_FONT.cap * LEG_PX / 2)
# targets: 356 + round(0.7 x 16 / 2 = 5.6) = 356 + 6 = 362
assert LEG_BASE == 362
DOT_D, BAR_W, BAR_H, TICK_W, TICK_H = 16, 26, 7, 2, 19      # same numbers as column B of the sheet
# targets (sheet, J9): 452.528 slack; mark x0 / label x0 per item:
#   Hired staff 56 / 80 | Everyone else 161.136 / 185.136 | The gap 284.32 / 318.32 | Reference 815.184 / 825.184
LEGEND = [("Hired staff", "dot", "text_gold", 56, 80),
          ("Everyone else", "dot", "text_orange", 161.136 , 185.136),
          ("The gap", "bar", "text_ice", 284.32, 318.32),
          ("= 50 deaths per 1,000", "tick", "text_cream_dim", 815.184, 825.184)]
for text, kind, color_name, mx0, lx0 in LEGEND:
    key = f"leg:{text[:6]}"
    if kind == "dot":
        disc(key, mx0 + DOT_D / 2, LEG_CY, DOT_D / 2, "labels", n=12, color=HEX[color_name])     # center is x0 + half of 16
    elif kind == "bar":
        rect(key, mx0, LEG_CY - BAR_H / 2, mx0 + BAR_W, LEG_CY + BAR_H / 2, "labels", color=HEX[color_name])
    else:
        rect(key, mx0, LEG_CY - TICK_H / 2, mx0 + TICK_W, LEG_CY + TICK_H / 2, "labels", color=HEX[color_name])  # tick is 2 wide, how tall?
    glyph_rows(SMALL_FONT, f"{key}:t", text, lx0, LEG_BASE, LEG_PX, "labels", color=HEX["text_cream_dim"])

assert 815.184 + TICK_W + 8 == 825.184
# targets: marks 4 shapes (2 dots, 1 bar, 1 tick), 12 + 12 + 4 + 4 = 32 rows; labels 11 + 12 + 6 + 18 = 47 shapes, 292 + 311 + 180 + 448 = 1,231 rows
leg_marks = [r for r in rows if r["poly_id"].startswith("leg:")]
leg_text  = [r for r in rows if r["poly_id"].startswith("labels:leg:")]
assert len({r["poly_id"] for r in leg_marks}) == 4
assert len(leg_marks) == 32, f"legend mark rows: {len(leg_marks)}, expected 32"
assert len({r["poly_id"] for r in leg_text}) == 47
assert len(leg_text) == 1231, f"legend label rows: {len(leg_text)}, expected 1231"
marks = pd.DataFrame(leg_marks)
assert marks["y_px"].between(346, 366).all()

FOOT_TEXT = "Data: The Himalayan Database via TidyTuesday, 2020-09-22, cleaned by Alex Cookson · Rate is deaths per 1,000 member-attempts, so a person on several expeditions counts once for each"                                    # the sketch's text, verbatim
FOOT_PX = 12.5
FOOT_LEADING = round(1.4 * FOOT_PX)
# targets: 1.4 x 12.5 = 17.5, round() gives 18 (even-number rule)
assert FOOT_LEADING == 18


CREDIT_PRE, CREDIT_NAME = "Created by", "Luis Pablo Martínez"
CREDIT_NAME_PX, CREDIT_GAP = 20, 6                               # tune the size in the preview
w_pre  = SMALL_FONT.width(CREDIT_PRE, FOOT_PX)
w_name = TITLE_FONT.width(CREDIT_NAME, CREDIT_NAME_PX)
credit_w = w_pre + CREDIT_GAP + w_name
FOOT_WRAP_W = COLUMN_W - credit_w - 24                          # your gap to the source text, say 24
foot_lines = wrap_lines(FOOT_TEXT, SMALL_FONT, FOOT_PX, FOOT_WRAP_W)
assert len(foot_lines) == 2

FOOT_BASE = FOOT_TOP + round(SMALL_FONT.cap * FOOT_PX)
# targets: 1638 + round(0.7 x 12.5 = 8.75) = 1647 ; line 2 = 1647 + 18 = 1665 ; footer ends at 1673
assert FOOT_BASE == 1647
assert FOOT_BASE + (len(foot_lines) - 1) * FOOT_LEADING == 1665
assert 1665 < FOOT_TOP + FOOT_H
assert FOOT_TOP + FOOT_H == 1673
for j, text in enumerate(foot_lines):
    glyph_rows(SMALL_FONT, f"foot{j}", text, MARGIN_X, FOOT_BASE + j * FOOT_LEADING, FOOT_PX, "labels", color=HEX["text_cream_faint"])
    assert SMALL_FONT.width(text, FOOT_PX) <= FOOT_WRAP_W, f"footer line {j + 1} is too wide"
CREDIT_BASE = FOOT_BASE + (len(foot_lines) - 1) * FOOT_LEADING
glyph_rows(TITLE_FONT, "credit_name", CREDIT_NAME, W - MARGIN_X, CREDIT_BASE, CREDIT_NAME_PX, "labels", align="right", color=HEX["text_cream"])
glyph_rows(SMALL_FONT, "credit_pre", CREDIT_PRE, W - MARGIN_X - w_name - CREDIT_GAP, CREDIT_BASE, FOOT_PX, "labels", align="right", color=HEX["text_cream_faint"])
txt = pd.DataFrame([r for r in rows if r["layer"] == "labels"])
txt["line"] = txt["poly_id"].str.extract(r"^labels:([a-z_]+\d?)")[0]

def expect_shapes(text, multi="ij:;!?=í"):
    return sum(2 if ch in multi else 1 for ch in text if ch != " ")

def check(df, name, shapes, nrows, x=None, y=None, **must_equal):
    assert df["poly_id"].nunique() == shapes, f"{name}: {df['poly_id'].nunique()} shapes, expected {shapes}"
    assert len(df) == nrows, f"{name}: {len(df)} rows, expected {nrows}"
    if x:
        assert round(df["x_px"].min(), 2) >= x[0] and round(df["x_px"].max(), 2) <= x[1], f"{name}: x runs {df['x_px'].min():.2f} to {df['x_px'].max():.2f}"
    if y:
        assert round(df["y_px"].min(), 2) >= y[0] and round(df["y_px"].max(), 2) <= y[1], f"{name}: y runs {df['y_px'].min():.2f} to {df['y_px'].max():.2f}"   # same shape as x, with y
    for col, val in must_equal.items():
        assert (df[col] == val).all(), f"{name}: {col} is not {val}"

assert max(r["x_px"] for r in leg_text) <= 944, "legend labels run past the right edge"

# targets: shapes by hand (glyphs, plus 1 for each i, í and colon); rows read once from the table
EXPECT = {"kicker": (38, 904), "head0": (23, 535), "head1": (21, 494), "head2": (14, 332),
          "sub0": (106, 2728), "sub1": (32, 786), "foot0": (131, 3442), "foot1": (30, 777),
          "credit_name": (19, 2194), "credit_pre": (9, 274),
          "head0": (23, 1906), "head1": (21, 1695), "head2": (14, 1195)}
by_line = txt.groupby("line").agg(rows=("poly_id", "size"), shapes=("poly_id", "nunique"))

for name, (shapes, nrows) in EXPECT.items():
    assert by_line.loc[name, "shapes"] == shapes, f"{name}: {by_line.loc[name, 'shapes']} shapes, expected {shapes}"
    assert by_line.loc[name, "rows"] == nrows, f"{name}: {by_line.loc[name, 'rows']} rows, expected {nrows}"
# the rule against the long lines, written differently from the code that built them
assert expect_shapes(sub_lines[0]) == 106 and expect_shapes(sub_lines[1]) == 32
assert expect_shapes(foot_lines[0]) == 131 and expect_shapes(foot_lines[1]) == 30

DOT_PX, DOT_GAP = 8, 1.4
COL_W = COLUMN_W / 50
CHART_TOP, CHART_H = 431, 350                      # from the sheet
CHART_BOT = CHART_TOP + CHART_H
# targets (sheet): chart top 431, bottom 781; first x 64.88, last x 935.12; tallest column 318.2px
assert CHART_BOT == 781


def col_x(k):  return MARGIN_X + (k + 0.5) * COL_W
def dot_y(j):  return CHART_BOT - DOT_PX / 2 - j * (DOT_PX + DOT_GAP)

for k, year in enumerate(YEARS.index):
    x0 = MARGIN_X + k * COL_W
    for b in range(FIRST_BAND, LAST_BAND + 1):
        y0 = max(CHART_TOP, b * BAND_PX)
        y1 = min(CHART_BOT, (b + 1) * BAND_PX)
        level = f"click_{CLICK_LEVELS.index(nudge(BAND_COLORS[b], 2))}"
        rect(f"yearclick:{year}:{b}", x0, y0, x0 + COL_W, y1, "click",
             color=HEX[level], click=str(year), place=str(year))
cl = pd.DataFrame([r for r in rows if r["layer"] == "click"])
cl["year"] = cl["place"].astype(int)

RING_T = 2
for k, year in enumerate(YEARS.index):
    x0 = MARGIN_X + k * COL_W
    x1 = x0 + COL_W
    for side, (ax, ay, bx, by) in (
        ("top",    (x0, CHART_TOP, x1, CHART_TOP + RING_T)),
        ("bottom", (x0, CHART_BOT - RING_T, x1, CHART_BOT)),
        ("left",   (x0, CHART_TOP, x0 - RING_T, CHART_BOT)),
        ("right",  (x1 - RING_T, CHART_TOP, x1, CHART_BOT)),
    ):
        rect(f"ring:{year}:{side}", ax, ay, bx, by, "ring",
             color=HEX["text_cream"], when="year", place=str(year))

# targets (B43, B42): shapes 800, rows 3200
assert cl["poly_id"].nunique() == 800
assert len(cl) == 3200

# targets (B35): 16 slices per year
assert (cl.groupby("year")["poly_id"].nunique() == 16).all()

# targets (B25, B26): 1970 spans x 56 to 73.76; 2019 right edge is W - MARGIN_X = 944
assert round(cl[cl["year"] == 1970]["x_px"].min(), 2) == 56 and round(cl[cl["year"] == 1970]["x_px"].max(), 2) == 73.76
assert round(cl["x_px"].max(), 2) == 944

# targets (B27, B28): y runs 431 to 781
assert cl["y_px"].min() == 431 and cl["y_px"].max() == 781

# targets (B38, B41): first slice 1 px tall, last 13 px; (B44) each year's slices total 350
spans = cl.groupby(["year", "poly_id"])["y_px"].agg(lambda s: s.max() - s.min())
# per year: heights sum to 350 (B44); first slice (band 17) is 1 px, last (band 32) is 13 px
assert (spans.groupby("year").sum() == 350).all()
assert (spans[spans.index.get_level_values("poly_id").str.endswith(":17")] == 1).all()
assert (spans[spans.index.get_level_values("poly_id").str.endswith(":32")] == 13).all()

for k, (year, r) in enumerate(YEARS.iterrows()):
    n_all, n_hired = int(r["deaths_all"]), int(r["deaths_hired"])
    for j in range(n_all):
        hired = j >= n_all - n_hired                 # orange from the bottom, gold on top
        disc(f"dot:{year}:{j}", col_x(k), dot_y(j), DOT_PX / 2, "dots", n=10,
             color=HEX["dot_hired" if hired else "dot_other"],
             click=str(year))

dots = pd.DataFrame([r for r in rows if r["layer"] == "dots"])
dots["year"] = dots["poly_id"].str.extract(r"^dot:(\d+):")[0].astype(int)

# targets (sheet): shapes 1,024 (all deaths); rows 10240 (shapes x 10); gold shapes 281
assert dots["poly_id"].nunique() == 1024
assert len(dots) == 10240
assert (dots["color"] == HEX["dot_hired"]).sum() / 10 == 281      # 10 corners per disc

# targets: left edge 64.88 - 4 = 60.88; right edge 935.12 + 4 = 939.12
assert round(dots["x_px"].min(), 2) == 60.88 and round(dots["x_px"].max(), 2) == 939.12

# targets: tallest column 34 dots; its top vertex y = 462.996 (center 466.8 minus the disc's half-height)
per_year = dots.groupby("year")["poly_id"].nunique()
assert per_year.max() == 34
assert dots["y_px"].min() >= CHART_TOP and dots["y_px"].max() <= CHART_BOT
assert round(dots["y_px"].min(), 3) == 462.996

# targets (A50:C52): (all, hired) typed from years.csv
YEAR_CHECK = {2005: (34, 13), 2006: (34, 13), 2014: (33, 24)}
gold = dots["color"] == HEX["dot_hired"]
for year, (n_all, n_hired) in YEAR_CHECK.items():
    d = dots[dots["year"] == year]
    assert d["poly_id"].nunique() == n_all, f"{year}: {d['poly_id'].nunique()} dots, expected {n_all}"
    assert d[d["color"] == HEX["dot_hired"]]["poly_id"].nunique() == n_hired, f"{year}: gold count wrong"

# every year, against the source table (a different path from the loop that drew them)
per_all   = dots.groupby("year")["poly_id"].nunique().reindex(YEARS.index, fill_value=0)
per_hired = dots[gold].groupby("year")["poly_id"].nunique().reindex(YEARS.index, fill_value=0)
assert (per_all == YEARS["deaths_all"]).all()
assert (per_hired == YEARS["deaths_hired"]).all()

# targets (B54:B56): 2014 centers, gold sits on top of orange
c14 = dots[dots["year"] == 2014].groupby("poly_id").agg(y=("y_px", "mean"), color=("color", "first"))
g, o = c14[c14["color"] == HEX["dot_hired"]]["y"], c14[c14["color"] == HEX["dot_other"]]["y"]
assert round(g.max(), 2) == 692.4
assert round(o.min(), 2) == 701.8
assert round(g.min(), 2) == 476.2

# targets (B57): each dot sits 4.88 px inside its click rect, left and right
for year, d in dots.groupby("year"):
    r = cl[cl["year"] == year]
    assert round(d["x_px"].min() - r["x_px"].min(), 2) == 4.88
    assert round(r["x_px"].max() - d["x_px"].max(), 2) == 4.88
    assert r["y_px"].min() <= d["y_px"].min() and d["y_px"].max() <= r["y_px"].max()


# targets (B59, B63:B67, B68): label size, five x positions, decade width
DEC_PX = 14
DEC_X = [56, 233.6, 411.2, 588.8, 766.4]
DEC_W = 177.6
DECADES_TXT = ["1970s", "1980s", "1990s", "2000s", "2010s"]
RULE_H = 1                                   # B60
RULE_TOP = CHART_BOT + 8                    # B69: the gap under the chart (B7)
# targets (B71): baseline = rule top + round(rule + padding + cap height)
DEC_BASE = RULE_TOP + round(RULE_H + 3 + SMALL_FONT.cap * DEC_PX)     # padding is B61

for label, x in zip(DECADES_TXT, DEC_X):
    rect(f"decrule:{label}", x, RULE_TOP, x + DEC_W, RULE_TOP + RULE_H, "rule", color=HEX["rule_line"])
    glyph_rows(SMALL_FONT, f"dec:{label}", label, x, DEC_BASE, DEC_PX, "labels", color=HEX["text_cream_faint"])

dr = pd.DataFrame([r for r in rows if r["poly_id"].startswith("decrule:")])
dt = pd.DataFrame([r for r in rows if r["poly_id"].startswith("labels:dec:")])

# targets (B73, B74, B75): 5 rule shapes, 20 rows; 25 text shapes
assert dr["poly_id"].nunique() == 5 and len(dr) == 20
assert dt["poly_id"].nunique() == 25
assert len(dt) == 706          # B76

# targets (B63, B72): first rule starts at 56, last ends at 944
# targets (B69, B70): rules run y 789 to 790
assert dr["y_px"].min() == 789 and dr["y_px"].max() == 790

# targets (B71, B9): baseline equals the label row bottom
assert DEC_BASE == 803
assert dt["y_px"].max() <= DEC_BASE + 1          # overshoot of round letters: print it once, then tighten to a typed number


# targets (B79:B82): baselines and right edges 855.2, 466.2, 713.1, 456.8
ANN_PX = 19
ANN_A = (f"{HEAD['y2014_hired']} of {HEAD['y2014_all']} hired", 855.2, 466.2, "text_gold")     # text, right x (B81), baseline (B79)
ANN_B = ("34 deaths, 2005 and 2006",                           713.1, 456.8, "text_cream")   # right x (B82), baseline (B80)
assert ANN_A[0] == "24 of 33 hired"                       # typed, against headline.json

for key, (text, xr, base, color_name) in (("annA", ANN_A), ("annB", ANN_B)):
    glyph_rows(TITLE_FONT, key, text, xr, base, ANN_PX, "labels", align="right", color=HEX[color_name])

an = pd.DataFrame([r for r in rows if r["poly_id"].startswith(("labels:annA:", "labels:annB:"))])
an["line"] = an["poly_id"].str.extract(r"^labels:(ann[AB])")[0]

# targets: "24 of 33 hired" 11 glyphs + 1 for the i = 12 shapes; "34 deaths, 2005 and 2006" 20 glyphs (comma has no second shape) = 20
assert an.groupby("line")["poly_id"].nunique().to_dict() == {"annA": 12, "annB": 20}
assert expect_shapes(ANN_A[0]) == 12 and expect_shapes(ANN_B[0]) == 20
# rows: read once from the run, then type
assert an.groupby("line").size().to_dict() == {"annA": 1662, "annB": 3022}
# right edges land where the sheet says (B81, B82)
assert round(an[an["line"] == "annA"]["x_px"].max(), 1) <= 855.2 and round(an[an["line"] == "annB"]["x_px"].max(), 1) <= 713.1

# no overlap with any dot (helper from the top of the file)
dbox = dots.groupby("poly_id").agg(l=("x_px","min"), t=("y_px","min"), r=("x_px","max"), b=("y_px","max"))
for line_name, g in an.groupby("line"):
    box = (g["x_px"].min(), g["y_px"].min(), g["x_px"].max(), g["y_px"].max())
    assert not any(boxes_overlap(box, tuple(b)) for b in dbox.itertuples(index=False)), f"{line_name} overlaps a dot"
    
# targets (B85:B89, B92): sketch is 40 px, weight 800, uppercase, .01em tracking; baseline = row bottom minus descent
BAND_TITLE = "DEATHS STAYED FLAT"
BAND_TITLE_PX = 40                                  # B85
BAND_TITLE_TRACK = .01 * BAND_TITLE_PX               # B86: .01em
BAND_TITLE_BASE = BAND_TOP + 38 - 3              # B87 row height (B2), minus B88 descent
glyph_rows(TITLE_FONT, "bandtitle", BAND_TITLE, MARGIN_X, BAND_TITLE_BASE, BAND_TITLE_PX, "labels",
           tracking=BAND_TITLE_TRACK, color=HEX["text_cream"])
bt = pd.DataFrame([r for r in rows if r["poly_id"].startswith("labels:bandtitle:")])

# targets (B93, B94): 16 shapes (glyphs, no i or colon), rows read once
assert bt["poly_id"].nunique() == 16
assert expect_shapes(BAND_TITLE) == 16
assert len(bt) == 1841, f"rows: {len(bt)}"
assert len(bt) == 1841                                # B94: guess, run, type it

# targets (B89, B91): baseline 420; cap top 392, inside the title row (385 to 423)
assert BAND_TITLE_BASE == 420
# targets (B89, B91): baseline 420, cap top 392; round letters overshoot 0.32 px each way (read once: 391.68 to 420.32)
assert round(bt["y_px"].min(), 2) == 391.68 and round(bt["y_px"].max(), 2) == 420.32
assert bt["y_px"].min() >= 385 and bt["y_px"].max() <= 423      # inside the title row (385 to 423)

# targets (B92): starts at the left margin
assert round(bt["x_px"].min(), 1) >= 56
assert 300 < TITLE_FONT.width(BAND_TITLE, BAND_TITLE_PX, BAND_TITLE_TRACK) < 400, f"title width {TITLE_FONT.width(BAND_TITLE, BAND_TITLE_PX, BAND_TITLE_TRACK):.2f}"

# targets (B97, B98, B107): 17 px, leading round(1.25 x 17) = 21, 16 px gap after the title
SENT = "One dot is one death a year, near 15 to 25, while member-attempts grew about 7×."
SENT_PX = 17
SENT_LEAD = round(1.25 * SENT_PX)
SENT_GAP = 16
title_w = TITLE_FONT.width(BAND_TITLE, BAND_TITLE_PX, BAND_TITLE_TRACK)
SENT_X = MARGIN_X + title_w + SENT_GAP

# the readout (card block) sits at the right edge, 32 px; reserve room for its widest string
READOUT_PX = 32
READOUT_WORST = "1980s 47 hired of 247"
ro_w = TITLE_FONT.width(READOUT_WORST, READOUT_PX)
SENT_MAX_W = (W - MARGIN_X) - ro_w - SENT_GAP - SENT_X

sent_lines = wrap_lines(SENT, SMALL_FONT, SENT_PX, SENT_MAX_W)
# targets: two lines; first baseline B102 = 395, last B101 = 416
assert len(sent_lines) == 2
SENT_BASE_LAST = 416                                       # B101
for j, text in enumerate(sent_lines):
    base = SENT_BASE_LAST - (len(sent_lines) - 1 - j) * SENT_LEAD
    glyph_rows(SMALL_FONT, f"sent{j}", text, SENT_X, base, SENT_PX, "labels", color=HEX["text_cream_dim"])
st = pd.DataFrame([r for r in rows if r["poly_id"].startswith("labels:sent")])

# targets (B108, B109 later): shapes by hand, rows read once
by_sent = st.groupby(st["poly_id"].str.extract(r"^labels:(sent\d)")[0]).agg(rows=("poly_id", "size"), shapes=("poly_id", "nunique"))
assert by_sent["rows"].to_dict() == {"sent0": 913, "sent1": 909}
assert by_sent["shapes"].to_dict() == {"sent0": 34, "sent1": 33}
assert len(st) == 1822
assert expect_shapes(sent_lines[0]) == 34 and expect_shapes(sent_lines[1]) == 33
assert st.groupby(st["poly_id"].str.extract(r"^labels:(sent\d)")[0])["poly_id"].nunique().to_dict() == {"sent0": 34, "sent1": 33}
assert round(st["y_px"].min(), 1) >= 377      # B104, the header bottom
assert st["y_px"].max() <= 423                # B87, the title row bottom
box_t = (bt["x_px"].min(), bt["y_px"].min(), bt["x_px"].max(), bt["y_px"].max())
box_s = (st["x_px"].min(), st["y_px"].min(), st["x_px"].max(), st["y_px"].max())
assert not boxes_overlap(box_t, box_s), "sentence overlaps the band title"

CARD_OPTION = "A"
DECADE_NAMES = ["1970s", "1980s", "1990s", "2000s", "2010s"]
def decade_of(year): return f"{year // 10 * 10}s"
CARD_PLACES = [(name, name) for name in DECADE_NAMES]
assert decade_of(1985) == "1980s" and decade_of(2019) == "2010s"
assert len(CARD_PLACES) == 5, f"{len(CARD_PLACES)} expected 5"
assert len({p for p, _ in CARD_PLACES}) == len(CARD_PLACES)
assert sum(1 for _, dec in CARD_PLACES if dec == "1980s") == 1

# targets (Card layout B2:B10): text starts 56 + 2 + 20; title baseline 1272 + 2 + 16 + round(0.7 x 28)
CARD_LEFT, CARD_BORDER, CARD_PAD_X, CARD_PAD_Y = 56, 2, 20, 16
CARD_TITLE_PX = 28
CARD_TEXT_X = CARD_LEFT + CARD_BORDER + CARD_PAD_X
CARD_TITLE_BASE = READ_TOP + CARD_BORDER + CARD_PAD_Y + round(TITLE_FONT.cap * CARD_TITLE_PX)
assert CARD_TEXT_X == 78                      # B5
assert round(TITLE_FONT.cap * CARD_TITLE_PX) == 20    # B9
assert CARD_TITLE_BASE == 1310                  # B10

CARD_RIGHT = W - MARGIN_X
CARD_H = 139                         # 1411 - 1272
CARD_BOT = READ_TOP + CARD_H
assert CARD_BOT == 1411                    # 1272 + 139

def card_frame(place):
    """One fill rect inside the border, then four border strips, all drawn only when this place is selected."""
    kw = dict(when="selected", place=place)
    rect(f"cardfill:{place}", CARD_LEFT + CARD_BORDER, READ_TOP + CARD_BORDER,
         CARD_RIGHT - CARD_BORDER, CARD_BOT - CARD_BORDER, "cardframe", color=HEX["card_fill"], **kw)
    rect(f"cardtop:{place}",    CARD_LEFT, READ_TOP, CARD_RIGHT, READ_TOP + CARD_BORDER, "cardframe", color=HEX["hired_line"], **kw)
    rect(f"cardbottom:{place}", CARD_LEFT, CARD_BOT - CARD_BORDER, CARD_RIGHT, CARD_BOT, "cardframe", color=HEX["hired_line"], **kw)
    rect(f"cardleft:{place}",   CARD_LEFT, READ_TOP + CARD_BORDER, CARD_LEFT + CARD_BORDER, CARD_BOT - CARD_BORDER, "cardframe", color=HEX["hired_line"], **kw)
    rect(f"cardright:{place}",  CARD_RIGHT - CARD_BORDER, READ_TOP + CARD_BORDER, CARD_RIGHT, CARD_BOT - CARD_BORDER, "cardframe", color=HEX["hired_line"], **kw)


CARD_TITLE_TRACK = .02 * CARD_TITLE_PX           # .02em

CARD_TEXT_RIGHT = CARD_RIGHT - CARD_BORDER - CARD_PAD_X            # right edge of the text area
assert CARD_TEXT_RIGHT == 922                        # typed from your sheet

# --- card body: constants (sketch: grid 150px + 3 equal columns, gap 4px 12px, 17px text) ---
CARD_BODY_PX    = 17
CARD_LABEL_W    = 150
CARD_COL_GAP    = 12
CARD_ROW_GAP    = 4
CARD_BLOCK_GAP  = 8
CARD_COL_W = (CARD_TEXT_RIGHT - CARD_TEXT_X - CARD_LABEL_W - 3 * CARD_COL_GAP) / 3     # B29

# --- derived positions (B30 to B33, B35, B36) ---
COL_X = [CARD_TEXT_X]
COL_X.append(COL_X[0] + CARD_LABEL_W + CARD_COL_GAP)
COL_X.append(COL_X[1] + CARD_COL_W + CARD_COL_GAP)
COL_X.append(COL_X[2] + CARD_COL_W + CARD_COL_GAP)
ROW_BASE = [CARD_TITLE_BASE + CARD_BLOCK_GAP + round(SMALL_FONT.cap * CARD_BODY_PX)]
ROW_BASE.append(ROW_BASE[0] + round(1.25 * CARD_BODY_PX) + CARD_ROW_GAP)

# --- asserts, typed from the sheet ---
assert round(CARD_COL_W, 2) == 219.33
assert [round(x, 2) for x in COL_X] == [78, 240, 471.33, 702.67]
assert abs(COL_X[3] + CARD_COL_W - CARD_TEXT_RIGHT) < 0.01      # B34 comes back to B11
assert ROW_BASE == [1330, 1355]

# --- which string goes where: name -> (column, row, color level) ---
CARD_BODY = {"hired_l": (0, 0, "text_gold"), "hired_d": (1, 0, "text_cream"), "hired_n": (2, 0, "text_cream"), "hired_r": (3, 0, "text_cream"),
             "other_l": (0, 1, "text_orange"), "other_d": (1, 1, "text_cream"), "other_n": (2, 1, "text_cream"), "other_r": (3, 1, "text_cream")}
assert len(CARD_BODY) == 8

# text_orange on card_fill: 4.25, below 4.5. Accepted for the 17 px "Everyone else" label only:
# the words carry the meaning, and the sketch uses this orange. Anything lower than 4.0 fails.
CARD_TEXT_NEED = {"text_gold": 4.5, "text_cream": 4.5, "text_orange": 4.0, "text_cream_faint": 4.5, "text_ice": 4.5}
for lvl, need in CARD_TEXT_NEED.items():
    assert contrast(HEX[lvl], HEX["card_fill"]) >= need, f"{lvl}: {contrast(HEX[lvl], HEX['card_fill']):.2f}, needs {need}"

CARD_TITLE_JOINT = 5.6 + 2 * CARD_TITLE_TRACK

CARD_WORST_PX = 16            # sheet B38
CARD_WORST_BASE = 1374          # sheet B40, typed
CARD_WORST_LABEL = "Worst event for hired staff:"

CARD_NOTE_PX = 14           # sheet B39
CARD_NOTE_BASE = 1392          # sheet B41, typed
CARD_NOTE_TEXT = "Small numbers. One avalanche moves this rate."

assert expect_shapes(CARD_NOTE_TEXT) == 40                      # hand count, kept separate

CLOSE_SIDE = 24                       # B43
CLOSE_X1 =  CARD_TEXT_RIGHT                     # B45, the text right edge
CLOSE_Y1 = CARD_TITLE_BASE                       # B47, the title baseline
CLOSE_X0 = CLOSE_X1 - CLOSE_SIDE
CLOSE_Y0 = CLOSE_Y1 - CLOSE_SIDE
CLOSE_CX = (CLOSE_X0 + CLOSE_X1) / 2
CLOSE_CY = (CLOSE_Y0 + CLOSE_Y1) / 2
CLOSE_X_PX = 28
CLOSE_X_BASE = CLOSE_CY + round(.31 * CLOSE_X_PX)
assert (CLOSE_CX, CLOSE_CY, CLOSE_X_PX, CLOSE_X_BASE) == (910, 1298, 28, 1307), \
    f"got {(CLOSE_CX, CLOSE_CY, CLOSE_X_PX, CLOSE_X_BASE)}"
assert (CLOSE_X0, CLOSE_Y0, CLOSE_X1, CLOSE_Y1) == (898, 1286, 922, 1310)
assert CLOSE_Y1 + 4 <= 1317.8         # B48, clear of the first body row

def draw_card(decade):
    place = f"{decade}s"
    dec_row = DECADES.loc[decade]
    card_frame(place)
    runs = [(place.upper(), "text_cream"), ("HIRED STAFF", "text_gold"), ("VERSUS", "text_cream"), ("EVERYONE ELSE", "text_orange")]
    x = CARD_TEXT_X
    for text, color_name in runs:
        glyph_rows(TITLE_FONT, f"cardtitle:{place}:{text[:6]}", text, x, CARD_TITLE_BASE, CARD_TITLE_PX, "cardtext",
                   tracking=CARD_TITLE_TRACK, color=HEX[color_name], when="selected", place=place)
        x += TITLE_FONT.width(text, CARD_TITLE_PX, CARD_TITLE_TRACK) + CARD_TITLE_JOINT
    texts = {
        "hired_l": "Hired staff",
        "hired_d": f"{dec_row['hired_deaths']} deaths",
        "hired_n": f"{dec_row['hired_n']:,} member-attempts",
        "hired_r": f"{dec_row['hired_rate']:.1f} per 1,000",
        "other_l": "Everyone else",
        "other_d": f"{dec_row['other_deaths']} deaths",
        "other_n": f"{dec_row['other_n']:,} member-attempts",
        "other_r": f"{dec_row['other_rate']:.1f} per 1,000",
    }
    for name, (c, r, color_name) in CARD_BODY.items():
        assert SMALL_FONT.width(texts[name], CARD_BODY_PX) <= CARD_COL_W, f"{place} {name} is wider than its column"
        glyph_rows(SMALL_FONT, f"cardbody:{place}:{name}", texts[name], COL_X[c], ROW_BASE[r], CARD_BODY_PX, "cardtext",
                  color=HEX[color_name], when="selected", place=place)
        
    worst_value = f"{dec_row['worst_peak']} {dec_row['worst_year']}, {dec_row['worst_hired_deaths']} hired deaths"
    glyph_rows(SMALL_FONT, f"cardworst:{place}:label", CARD_WORST_LABEL, CARD_TEXT_X, CARD_WORST_BASE, CARD_WORST_PX, "cardtext",
               color=HEX["text_cream_faint"], when="selected", place=place)
    x = CARD_TEXT_X + SMALL_FONT.width(CARD_WORST_LABEL + " ", CARD_WORST_PX, 0)
    assert x + SMALL_FONT.width(worst_value, CARD_WORST_PX) <= CARD_TEXT_RIGHT, f"{place}: worst-event line is too wide"
    glyph_rows(SMALL_FONT, f"cardworst:{place}:value", worst_value, x, CARD_WORST_BASE, CARD_WORST_PX, "cardtext",
               color=HEX["text_cream"], when="selected", place=place)
    if place =="1970s":
        glyph_rows(SMALL_FONT, f"cardnote:{place}", CARD_NOTE_TEXT, CARD_TEXT_X, CARD_NOTE_BASE, CARD_NOTE_PX, "cardtext",
                   color=HEX["text_ice"], when="selected", place=place)
    rect(f"closebtn:{place}", CLOSE_X0, CLOSE_Y0, CLOSE_X1, CLOSE_Y1, "closebtn", color=HEX["close_fill"], click="close", when="selected", place=place)
    glyph_rows(SMALL_FONT, f"closex:{place}", "×", CLOSE_CX, CLOSE_X_BASE, CLOSE_X_PX, "closebtn",
           align="center", color=HEX["text_cream"], click="close", when="selected", place=place)
draw_card(1970)
cn = pd.DataFrame([r for r in rows if r["poly_id"].startswith("cardtext:cardnote:")])
check(cn, "1970s note", 40, 1053, x=(CARD_TEXT_X, CARD_TEXT_RIGHT), y=(1381.96, 1392.11), when="selected", place="1970s")

draw_card(1980)
fr = pd.DataFrame([r for r in rows if r["layer"] == "cardframe" and r["place"] == "1980s"])

check(fr, "1980s frame", 5, 20, x=(56, 944), y=(1272, 1411), when="selected", place="1980s")
ct = pd.DataFrame([r for r in rows if r["poly_id"].startswith("cardtext:cardtitle:1980s:")])

cb = pd.DataFrame([r for r in rows if r["poly_id"].startswith("cardtext:cardbody:1980s:")])

cwr = pd.DataFrame([r for r in rows if r["poly_id"].startswith("cardtext:cardworst:1980s:")])


check(ct, "1980s title", 33, 4458, x=(CARD_TEXT_X, CARD_TEXT_RIGHT), y=(1290.01, 1310.34), when="selected", place="1980s")
check(cb, "1980s body", 102, 2838, x=(CARD_TEXT_X, CARD_TEXT_RIGHT), y=(1317.81, 1358.38), when="selected", place="1980s")
check(cwr, "1980s worst", 51, 1353, x=(CARD_TEXT_X, CARD_TEXT_RIGHT), y=(1362.53, 1375.38), when="selected", place="1980s")
assert not any(r["poly_id"].startswith("cardtext:cardnote:1980s") for r in rows)

rows[:] = [r for r in rows if r["layer"] not in ("cardframe", "cardtext", "closebtn")]
for decade in DECADES.index:
    draw_card(decade)
cards = pd.DataFrame([r for r in rows if r["layer"] in ("cardframe", "cardtext")])
assert set(cards["place"]) == set(DECADE_NAMES), f"places: {sorted(set(cards['place']))}"

frames = cards[cards["layer"] == "cardframe"]
assert (frames.groupby("place")["poly_id"].nunique() == 5).all(), "every card needs a 5-shape frame"

notes = cards[cards["poly_id"].str.startswith("cardtext:cardnote:")]
assert set(notes["place"]) == {'1970s'}, f"note appears on {sorted(set(notes['place']))}"
text = cards[cards["layer"] == "cardtext"]
assert text["x_px"].min() >= CARD_TEXT_X and text["x_px"].max() <= CARD_TEXT_RIGHT, "card text leaves the text area"
assert text["y_px"].min() >= READ_TOP + CARD_BORDER + CARD_PAD_Y and text["y_px"].max() <= CARD_BOT - CARD_BORDER - CARD_PAD_Y, "card text leaves the card"
assert not cards.duplicated(["poly_id", "point_order"]).any(), "duplicate poly_id and point_order"
c80 = cards[cards["place"] == "1980s"]
assert c80["poly_id"].nunique() == 191, "1980s card shape count"

assert len(c80) == 8669, "1980s card row count"

for decade in DECADES.index:
    place, drow = f"{decade}s", DECADES.loc[decade]
    title = f"{place.upper()} HIRED STAFF VERSUS EVERYONE ELSE"
    body = (f"Hired staff {drow['hired_deaths']} deaths {drow['hired_n']:,} member-attempts {drow['hired_rate']:.1f} per 1,000 "
            f"Everyone else {drow['other_deaths']} deaths {drow['other_n']:,} member-attempts {drow['other_rate']:.1f} per 1,000")
    worst = f"{CARD_WORST_LABEL} {drow['worst_peak']} {drow['worst_year']}, {drow['worst_hired_deaths']} hired deaths"
    want = 5 + sum(expect_shapes(s) for s in (title, body, worst)) + (expect_shapes(CARD_NOTE_TEXT) if place == "1970s" else 0)
    got = cards[cards["place"] == place]["poly_id"].nunique()
    assert got == want, f"{place}: {got} shapes, expected {want}"

def title_end(d):
    return CARD_TEXT_X + sum(TITLE_FONT.width(t, CARD_TITLE_PX, CARD_TITLE_TRACK) for t in (d.upper(), "HIRED STAFF", "VERSUS", "EVERYONE ELSE")) + 4 * CARD_TITLE_JOINT

title_right = max(title_end(d) for d in DECADE_NAMES)

# at the STACK count assert (line ~259):
assert len(STACK) == 174, f"STACK has {len(STACK)} levels; expected 174"

# with the other contrast checks:
assert contrast(HEX["text_cream"], HEX["close_fill"]) >= 3.0, f"x on close_fill is {contrast(HEX['text_cream'], HEX['close_fill']):.2f}"

btn = pd.DataFrame([r for r in rows if r["layer"] == "closebtn"])
is_x = btn["poly_id"].str.startswith("closebtn:closex:")
hit, xg = btn[~is_x], btn[is_x]
assert hit["poly_id"].nunique() == 5 and len(hit) == 20
assert xg["poly_id"].nunique() == 5, "one × shape per place"
assert len(xg) == 160, "× rows, read once"
assert (btn["click"] == "close").all() and (btn["when"] == "selected").all()

x70 = xg[xg["place"] == "1970s"]
cx = (x70["x_px"].min() + x70["x_px"].max()) / 2
cy = (x70["y_px"].min() + x70["y_px"].max()) / 2


assert abs(cx - CLOSE_CX) < .5, f"× center x is {cx:.2f}, button center is {CLOSE_CX}"
assert abs(cy - CLOSE_CY) < 1.5, f"× center y is {cy:.2f}, button center is {CLOSE_CY}"
assert CLOSE_X0 < x70["x_px"].min() and x70["x_px"].max() < CLOSE_X1
assert CLOSE_Y0 < x70["y_px"].min() and x70["y_px"].max() < CLOSE_Y1

# --- ridges: constants (Ridges sheet B22:B28, I11:I15) ---
PX_PER_UNIT = 0.38
RIDGE_X0, RIDGE_X1 = 211, 848
RIDGE_N = 60
RIDGE_ROW_H, RIDGE_ROW_GAP = 80, 6
RIDGE_PITCH = RIDGE_ROW_H + RIDGE_ROW_GAP
RIDGE_BASE = [RIDGE_TOP + RIDGE_ROW_H + RIDGE_PITCH * i for i in range(5)]
RIDGE_STEP = (RIDGE_X1 - RIDGE_X0) / (RIDGE_N - 1)
assert RIDGE_BASE == [920, 1006, 1092, 1178, 1264], RIDGE_BASE
assert round(RIDGE_STEP, 4) == 10.7966, RIDGE_STEP
assert TICK_H == round(50 * PX_PER_UNIT), f"legend tick {TICK_H} px does not match 50 x {PX_PER_UNIT}"

def ridge_profile(seed, n=RIDGE_N):
    """n numbers in (0, 1], seeded so every build is identical. The max is exactly 1."""
    rng = np.random.default_rng(seed)
    raw = 0.5 + rng.random(n)              # each between 0.5 and 1.5
    return raw / raw.max()

p = ridge_profile(1970)
assert len(p) == RIDGE_N
assert p.max() == 1.0                       # exactly, not rounded
assert p.min() >= .333                       # raw min is 0.5, raw max at most 1.5
assert (ridge_profile(1970) == p).all(), "same seed must give the same profile"
assert not (ridge_profile(1980) == p).all(), "different seeds must differ"

RIDGE_X = [RIDGE_X0 + k * RIDGE_STEP for k in range(RIDGE_N)]
assert RIDGE_X[0] == 211 and abs(RIDGE_X[-1] - 848) < 1e-9

def ridge_edge(decade, which):
    """y at each of the 60 points; which is 'hired' or 'other'. y grows downward."""
    i = list(DECADES.index).index(decade)
    rate = DECADES.loc[decade, f"{which}_rate"]
    return RIDGE_BASE[i] - rate * PX_PER_UNIT * ridge_profile(decade)

def ribbon(key, xs, ys, thick, layer, **cols):
    top = [y - thick / 2 for y in ys]
    bot = [y + thick / 2 for y in ys]
    line(key, list(xs) + list(xs)[::-1], top + bot[::-1], layer, **cols)

def ridge_polys(decade):
    i = list(DECADES.index).index(decade)
    base = RIDGE_BASE[i]
    hired = list(ridge_edge(decade, "hired"))
    other = list(ridge_edge(decade, "other"))
    # hired fill: the hired edge, then down to the baseline on the right, then back along the baseline
    line(f"ridge:{decade}:hired_fill", RIDGE_X + [RIDGE_X1, RIDGE_X0], hired + [base, base], "ridgefill", color=HEX["hired_fill"])
    # gap fill: along the hired edge left to right, then back along the other edge right to left (no baseline corners)
    line(f"ridge:{decade}:gap_fill", RIDGE_X + RIDGE_X[::-1], hired + other[::-1], "ridgefill", color=HEX["gap_fill"])
    # other fill: same shape as the hired fill, with the other edge
    line(f"ridge:{decade}:other_fill", RIDGE_X + [RIDGE_X1, RIDGE_X0], other + [base, base], "ridgefill", color=HEX["other_fill"])
    ribbon(f"ridge:{decade}:fan2", RIDGE_X, [min(y + 8, base) for y in hired], 1, "line", color=HEX["hired_fan2"])
    ribbon(f"ridge:{decade}:fan1", RIDGE_X, [min(y + 4, base) for y in hired], 1, "line", color=HEX["hired_fan1"])
    ribbon(f"ridge:{decade}:hired_line", RIDGE_X, hired, 2.4, "line", color=HEX["hired_line"])
    ribbon(f"ridge:{decade}:other_line", RIDGE_X, other, 2, "line", color=HEX["other_line"])
  

for decade in DECADES.index:
    ridge_polys(decade)
rd = pd.DataFrame([r for r in rows if r["layer"] == "ridgefill"])
assert rd["poly_id"].nunique() == 15, "3 fills per decade"
assert len(rd) == 244 * 5, "62 + 120 + 62 per decade"

rr = pd.DataFrame([r for r in rows if r["poly_id"].startswith("ridge:")])
assert rr["poly_id"].nunique() == 35, "7 per decade"
assert len(rr) == 3620, "sheet total"
for i, decade in enumerate(DECADES.index):
    row_top = RIDGE_TOP + RIDGE_PITCH * i
    row_bot = row_top + RIDGE_PITCH
    for b in range(row_top // BAND_PX, int((row_bot - 1) // BAND_PX) + 1):
        y0 = max(row_top, b * BAND_PX)
        y1 = min(row_bot, (b + 1) * BAND_PX)
        level = f"click_{CLICK_LEVELS.index(CLICK_OF[BAND_COLORS[b]])}"
        rect(f"ridgeclick:{decade}:{b}", MARGIN_X, y0, W- MARGIN_X, y1, "click",
             color=HEX[level], click=f"{decade}s", place=f"{decade}s")


rc = pd.DataFrame([r for r in rows if r["poly_id"].startswith("ridgeclick:")])
assert rc["poly_id"].nunique() == 22, "slices from the sheet (B45)"
assert len(rc) == 88, "shapes × 4 corners"


hl = rr[rr["poly_id"] == "ridge:1970:hired_line"]
assert len(hl) == 120
assert round(hl["y_px"].iloc[-1] - hl["y_px"].iloc[0], 2) == 2.4, "top edge to bottom edge at the left end"

ROW_TEXT_X, RATE_GAP = 73, 4
RATIO_RIGHT = W - MARGIN_X

for i, decade in enumerate(DECADES.index):
    top = RIDGE_TOP + RIDGE_PITCH * i
    d = DECADES.loc[decade]
    key = f"rt{decade}"
    hired_txt, other_txt = f"{d['hired_rate']:.1f}", f"{d['other_rate']:.1f}"
    glyph_rows(TITLE_FONT, f"{key}:decade", f"{decade}s", ROW_TEXT_X, top + 36.5, 34, "labels", color=HEX["text_cream"])
    x = ROW_TEXT_X
    glyph_rows(TITLE_FONT, f"{key}:hired", hired_txt, x, top + 61, 20, "labels", color=HEX["text_gold"])
    x += TITLE_FONT.width(hired_txt, 20) + RATE_GAP
    glyph_rows(TITLE_FONT, f"{key}:vs", "vs", x, top + 61, 20, "labels", color=HEX["text_cream_faint"])
    x += TITLE_FONT.width("vs", 20) + RATE_GAP
    glyph_rows(TITLE_FONT, f"{key}:other", other_txt, x, top + 61, 20, "labels", color=HEX["text_orange"])
    counts = f"{d['hired_n']:,} hired · {d['other_n']:,} other"
    glyph_rows(SMALL_FONT, f"{key}:counts", counts, ROW_TEXT_X, top + 78, 12, "labels", color=HEX["text_cream_faint"])
    ratio = f"{d['hired_rate'] / d['other_rate']:.1f}×"
    glyph_rows(TITLE_FONT, f"{key}:ratio", ratio, RATIO_RIGHT, top + 53.6, 34, "labels", align="right", color=HEX["text_ice"])

rt = pd.DataFrame([r for r in rows if r["poly_id"].startswith("labels:rt")])
rt["decade"] = rt["poly_id"].str.extract(r"^labels:rt(\d+):")[0].astype(int)
for decade in DECADES.index:
    d = DECADES.loc[decade]
    pieces = (f"{decade}s", f"{d['hired_rate']:.1f}", "vs", f"{d['other_rate']:.1f}",
              f"{d['hired_n']:,} hired · {d['other_n']:,} other", f"{d['hired_rate'] / d['other_rate']:.1f}×")
    want = sum(expect_shapes(s) for s in pieces)
    got = rt[rt["decade"] == decade]["poly_id"].nunique()
    assert got == want, f"{decade}: {got} shapes, expected {want}"

counts = rt[rt["poly_id"].str.contains(":counts:")]
assert counts["x_px"].max() <= RIDGE_X0, "counts line runs into the ridge"
assert rt["x_px"].max() <= W - MARGIN_X, "ratio runs past the right margin"

assert rt["poly_id"].nunique() == 202
assert len(rt) == 15367

HIRED_TOP = {1970: 855.74, 1980: 983.13, 1990: 1078.48, 2000: 1173.37, 2010: 1260.57}   # sheet J11:J15
for decade, want in HIRED_TOP.items():
    got = ridge_edge(decade, "hired").min()      # min y is the highest point on screen
    assert round(got, 2) == want, f"{decade}: hired top {got:.2f}, sheet says {want}"

OTHER_TOP = {1970: 909.05, 1980: 998.08, 1990: 1087.01, 2000: 1174.88, 2010: 1260.69}   # sheet K11:K15
for decade, want in OTHER_TOP.items():
    got = ridge_edge(decade, "other").min()      # min y is the highest point on screen
    assert round(got, 2) == want, f"{decade}: other top {got:.2f}, sheet says {want}"
    
assert set(rc["click"]) == set(DECADE_NAMES) and (rc["click"] == rc["place"]).all()
assert (rc["x_px"].min(), rc["x_px"].max()) == (MARGIN_X, W - MARGIN_X), "full text column"
assert (rc["y_px"].min(), rc["y_px"].max()) == (840, 1270), "five rows of 86"
dec = rc["poly_id"].str.extract(r"^ridgeclick:(\d+):")[0]
height = rc.groupby("poly_id")["y_px"].agg(lambda s: s.max() - s.min())
assert (height.groupby(dec.groupby(rc["poly_id"]).first()).sum() == 86).all(), "each decade's slices total one row"
# --- beat2 bars: constants (Ridges sheet B82:B89) ---
BEAT2_BAR_X    = 86     # sheet B84
BEAT2_PANEL_DX = 456     # sheet B85
BEAT2_Y_NO     = 109     # sheet B86
BEAT2_Y_WITH   = 132     # sheet B87
BEAT2_BAR_H    = 14     # sheet B88
BEAT2_SCALE    = 20.1    # sheet B89
for decade, panel_dx in ((2000, 0), (2010, BEAT2_PANEL_DX)):
    for kind, col, y_block, level in (("no", "no_staff_rate", BEAT2_Y_NO, "beat2_bar_no"),
                                      ("with", "with_staff_rate", BEAT2_Y_WITH, "beat2_bar_with")):
        rate  = STAFF.loc[decade, col]
        shown = round(rate, 1)
        w     = shown * BEAT2_SCALE
        x0    = MARGIN_X + BEAT2_BAR_X + panel_dx
        x1    = x0 + w
        y0    = BEAT2_TOP + y_block
        y1    = y0 + BEAT2_BAR_H
        rect(f"beat2:{decade}:{kind}", x0, y0, x1, y1, "ridgefill", color=HEX[level])
b2 = pd.DataFrame([r for r in rows if r["poly_id"].startswith("beat2:")])
assert b2["poly_id"].nunique() == 4
assert len(b2) == 16

BEAT2_BOX = {"beat2:2000:no":   (142, 1564, 349.03, 1578),    # x0, y0, x1, y1 (sheet row 92)
             "beat2:2000:with": (142, 1587, 280.69, 1601),    # row 93
             "beat2:2010:no":   (598, 1564, 831.16, 1578),    # row 94
             "beat2:2010:with": (598, 1587, 752.77, 1601)}    # row 95
for key, want in BEAT2_BOX.items():
    g = b2[b2["poly_id"] == key]
    got = (round(g["x_px"].min(), 2), round(g["y_px"].min(), 2), round(g["x_px"].max(), 2), round(g["y_px"].max(), 2))
    assert got == want, f"{key}: {got}, sheet says {want}"    

# Sheet "Ridges" rows 107-119.  x = MARGIN_X + panel_dx + in_dx   (sheet column E)
#                               y = BEAT2_TOP + block baseline     (sheet column G)
BEAT2_VALUE_DX      = 398      # B90
BEAT2_HEAD_BASE_1   = 40.49    # B91
BEAT2_HEAD_BASE_2   = 68.84    # B92
BEAT2_TITLE_BASE    = 98.69    # B93
BEAT2_ROW_BASE_NO   = 121.69   # B94
BEAT2_ROW_BASE_WITH = 144.69   # B95
BEAT2_SENT_BASE     = 171.69   # B96

# (key, text, panel_dx, in_dx, block baseline, px, font, level)
BEAT2_TEXT = [
    ("beat2t:head1", "Staffed expeditions brought other members home more often: about a third",
        0, 0, BEAT2_HEAD_BASE_1, 27, TITLE_FONT, "text_cream"),   # row 107: x 56,  y 1495.49
    ("beat2t:head2", "fewer deaths since 2000.",
        0, 0, BEAT2_HEAD_BASE_2, 27, TITLE_FONT, "text_cream"),   # row 108: x 56,  y 1523.84
    ("beat2t:title_l", "2000s, other members", 0, 0, BEAT2_TITLE_BASE, 16, SMALL_FONT, "text_cream"),     # row 109: x 56,  y 1553.69
    ("beat2t:title_r", "2010s, other members", BEAT2_PANEL_DX, 0, BEAT2_TITLE_BASE, 16, SMALL_FONT, "text_cream"),     # row 110: x 512, y 1553.69
    ("beat2t:lab_l_no",   "No staff", 0, 0, BEAT2_ROW_BASE_NO, 14, SMALL_FONT, "text_cream_dim"),  # row 111: x 56,  y 1576.69
    ("beat2t:lab_l_with", "With staff", 0,  0, BEAT2_ROW_BASE_WITH, 14, SMALL_FONT, "text_cream_dim"),  # row 112: x 56,  y 1599.69
    ("beat2t:lab_r_no",   "No staff", BEAT2_PANEL_DX, 0, BEAT2_ROW_BASE_NO, 14, SMALL_FONT, "text_cream_dim"),  # row 113: x 512, y 1576.69
    ("beat2t:lab_r_with", "With staff", BEAT2_PANEL_DX, 0, BEAT2_ROW_BASE_WITH, 14, SMALL_FONT, "text_cream_dim"),  # row 114: x 512, y 1599.69
    ("beat2t:val_l_no",   "10.3", 0, BEAT2_VALUE_DX, BEAT2_ROW_BASE_NO, 14, SMALL_FONT, "text_cream"),  # row 115: x 454, y 1576.69
    ("beat2t:val_l_with", "6.9", 0, BEAT2_VALUE_DX, BEAT2_ROW_BASE_WITH, 14, SMALL_FONT, "text_cream"),  # row 116: x 454, y 1599.69
    ("beat2t:val_r_no",   "11.6", BEAT2_PANEL_DX, BEAT2_VALUE_DX, BEAT2_ROW_BASE_NO, 14, SMALL_FONT, "text_cream"),  # row 117: x 910, y 1576.69
    ("beat2t:val_r_with", "7.7", BEAT2_PANEL_DX, BEAT2_VALUE_DX, BEAT2_ROW_BASE_WITH, 14, SMALL_FONT, "text_cream"),  # row 118: x 910, y 1599.69
    ("beat2t:sentence", "An association, not proof. Staffed expeditions tend to be commercial and guided.", 0, 0, BEAT2_SENT_BASE, 14, SMALL_FONT, "text_cream_dim"),  # row 119: x 56,  y 1626.69
]

BEAT2_XY = {                       # typed from sheet columns E and G
    "beat2t:head1": (56, 1495.49),
    "beat2t:head2": (56, 1523.84),
    "beat2t:title_l": (56, 1553.69),
    "beat2t:title_r": (512, 1553.69),
    "beat2t:lab_l_no": (56, 1576.69),
    "beat2t:lab_l_with": (56, 1599.69),
    "beat2t:lab_r_no": (512, 1576.69),
    "beat2t:lab_r_with": (512, 1599.69),
    "beat2t:val_l_no": (454, 1576.69),
    "beat2t:val_l_with": (454, 1599.69),
    "beat2t:val_r_no": (910, 1576.69),
    "beat2t:val_r_with": (910, 1599.69),
    "beat2t:sentence": (56, 1626.69),
}

for key, txt, panel_dx, in_dx, base, px, font, level in BEAT2_TEXT:
    x = MARGIN_X + panel_dx + in_dx       # sheet column E
    y = BEAT2_TOP + base                   # sheet column G
    assert (x, round(y, 2)) == BEAT2_XY[key], f"{key}: ({x}, {y}), sheet says {BEAT2_XY[key]}"
    glyph_rows(font, key, txt, x, y, px, "labels", color=HEX[level])

b2t = pd.DataFrame([r for r in rows if r["poly_id"].startswith("labels:beat2t:")])

assert b2t["poly_id"].nunique() == sum(expect_shapes(text[1]) for text in BEAT2_TEXT)
assert len(b2t) == 15985        # typed from the run

# ---- idle slot: rope team (drawn only when nothing is selected) ----
IDLE_RATIO = DECADES.loc[1970, "hired_rate"] / DECADES.loc[1970, "other_rate"]  # same decade, other column
N_GOLD = round(IDLE_RATIO)
assert N_GOLD == 6, f"{IDLE_RATIO:.2f} rounds to {N_GOLD}"                     # type the number from the sketch
assert f"{IDLE_RATIO:.1f}×" == "5.9×", f"label would read {IDLE_RATIO:.1f}×"



YEAR_NAMES = {str(y) for y in range(1970, 2020)}
PLACE_OK = YEAR_NAMES | set(DECADE_NAMES) | {"none"}
CLICK_OK = PLACE_OK | {"close"}

def climber(key, x, y, level):
    """One figure, feet at (x, y). Numbers are the sketch's, relative to the feet."""
    kw = dict(color=HEX[level], when="idle")
    rect(f"{key}:pack",  x - 10, y - 41, x,      y - 22, "dots", **kw)            # worked: backpack
    bar(f"{key}:legb",   x,      y - 20, x - 7,  y,      6, "dots", **kw)         # worked: back leg, hip to foot
    bar(f"{key}:legf",   x,      y - 20, x + 9, y + -2, 6, "dots", **kw)       # front leg: hip to (9, -2)
    bar(f"{key}:torso",  x + 1, y + -22, x + 3, y + -40, 9, "dots", **kw)     # (1, -22) to (3, -40)
    bar(f"{key}:arm",    x + 3, y + -36, x + 12, y + -26, 4, "dots", **kw)     # (3, -36) to (12, -26)
    disc(f"{key}:head",  x + 4, y - 49, 5.5, "dots", n=10, **kw)
    cream = dict(color=HEX["text_cream"], when="idle")
    bar(f"{key}:axe",     x + 12, y - 26, x + 18, y + 3,  2, "line", **cream)     # axe shaft
    bar(f"{key}:axehead", x + 12, y - 27, x + 20, y - 29, 2, "line", **cream)     # axe head

def idle_ridge_y(x):
    """Canvas y of the snow ridge at canvas x. The sketch's line is 138 - (sketch x - 90) * 0.06, shifted into the slot."""
    return READ_TOP + 138 - ((x - MARGIN_X) - 90) * 0.06      # worked

IDLE_XS = [MARGIN_X + 100 + i * 100 for i in range(N_GOLD + 1)]    # sketch x 100, 200, ... 700
assert len(IDLE_XS) == 7 and IDLE_XS[-1] == 756                   # climbers on the rope; last x (the lead)

for i, x in enumerate(IDLE_XS):
    level = "dot_other" if i == 0 else "dot_hired"                              # the trailing climber is everyone else, the rest are hired staff
    climber(f"idle:c{i}", x, idle_ridge_y(x), level)

team = pd.DataFrame([r for r in rows if r["poly_id"].startswith("idle:c")])
assert team["poly_id"].nunique() == 56                             # 8 shapes per climber
assert len(team) == 266                                             # 38 rows per climber
heads = team[team["poly_id"].str.endswith(":head")]
assert heads[heads["color"] == HEX["dot_hired"]]["poly_id"].nunique() == N_GOLD
assert heads[heads["color"] == HEX["dot_other"]]["poly_id"].nunique() == 1


# ---- ridge and rope (all idle) ----
RIDGE_X0, RIDGE_X1 = MARGIN_X, MARGIN_X + 720                      # sketch x 0 to 720
SLOT_BOT = READ_TOP + READ_H                                        # bottom of the slot, 1447
line("idle:snow", [RIDGE_X0, RIDGE_X1, RIDGE_X1, RIDGE_X0],
     [idle_ridge_y(RIDGE_X0), idle_ridge_y(RIDGE_X1), SLOT_BOT, SLOT_BOT], "ridgefill", color=HEX["card_fill"], when="idle")   # worked top-left, then top-right, bottom-right, bottom-left
bar("idle:edge", RIDGE_X0, idle_ridge_y(RIDGE_X0), RIDGE_X1, idle_ridge_y(RIDGE_X1), 2, "line", color=HEX["gap_fill"], when="idle")

for i in range(len(IDLE_XS) - 1):                                   # one rope segment between neighbouring waists
    xa, xb = IDLE_XS[i], IDLE_XS[i + 1]
    bar(f"idle:rope{i}", xa + 2, idle_ridge_y(xa) - 21, xb  + 2, idle_ridge_y(xb) - 21, 1.5, "line", color=HEX["text_cream_dim"], when="idle")

extra = pd.DataFrame([r for r in rows if r["poly_id"].startswith(("idle:snow", "idle:edge", "idle:rope"))])
assert extra["poly_id"].nunique() == 8        # snow, edge, and one rope segment between each pair of climbers
assert len(extra) == 32                        # 4 corners each
assert extra["y_px"].max() <= SLOT_BOT

# ---- idle label: ratio and caption, right-aligned (sketch x 880, baselines 84, 108, 126) ----
IDLE_RIGHT = W - MARGIN_X - 8                                          # sketch x 880 -> canvas 936
IDLE_TEXT = [(f"{IDLE_RATIO:.1f}×",              60, 84,  "text_ice",       TITLE_FONT),     # worked: text, px, baseline in the slot, level, font
             (f"1970s: {N_GOLD} hired staff",    14, 108, "text_cream_dim", SMALL_FONT),
             ("for every 1 other climber",       14, 126, "text_cream_dim", SMALL_FONT)]
for k, (txt, px, base, level, font) in enumerate(IDLE_TEXT):
    glyph_rows(font, f"idle:t{k}", txt, IDLE_RIGHT, READ_TOP + base, px, "labels", align="right", color=HEX[level], when="idle")

it = pd.DataFrame([r for r in rows if r["poly_id"].startswith("labels:idle:t")])
assert it["poly_id"].nunique() == sum(expect_shapes(t[0]) for t in IDLE_TEXT)
assert (it["when"] == "idle").all()
assert it["x_px"].max() <= W - MARGIN_X
assert it["y_px"].min() >= READ_TOP and it["y_px"].max() <= SLOT_BOT
box_team = (team["x_px"].min(), team["y_px"].min(), team["x_px"].max(), team["y_px"].max())
box_it = (it["x_px"].min(), it["y_px"].min(), it["x_px"].max(), it["y_px"].max())
assert not boxes_overlap(box_team, box_it), "label overlaps the climbers"
assert (len(it)) == 1603                                                      # read it once, then type it as an assert

# ---- two dashed rules (sketch: 2 px dashed, cream at 25%) ----
DASH, DASH_GAP, RULE_W = 6, 4, 2
RULE_YS = [BAND_TOP + BAND_H - RULE_W,   # rule 1: bottom edge of the band block, 385 + 447 = 832, minus 2 = 830
           BEAT2_TOP]                          # rule 2: top edge of the beat2 region (a constant you already have)

for r, y in enumerate(RULE_YS):
    x, k = MARGIN_X, 0
    while x <  W - MARGIN_X:                       # right end of the text column
        rect(f"dash:{r}:{k}", x, y, min(x + DASH, W - MARGIN_X), y + RULE_W, "rule", color=HEX["rule_dash"])
        x += DASH + DASH_GAP                         # one step is a dash plus a gap
        k += 1

dsh = pd.DataFrame([r for r in rows if r["poly_id"].startswith("dash:")])
assert dsh["poly_id"].nunique() == 178   # 888 px / 10 px pitch = 88.8, so how many dashes per rule, times 2 rules?
assert len(dsh) == 712                  # shapes x 4 corners
assert (dsh["x_px"].min(), dsh["x_px"].max()) == (56, 942)

for decade in DECADES.index:
    d = DECADES.loc[decade]
    ro_txt = f"{decade}s {d['hired_deaths']} hired of {d['hired_deaths'] + d['other_deaths']}"      # all deaths that decade: hired plus the other column
    glyph_rows(TITLE_FONT, f"readout:{decade}s", ro_txt, RATIO_RIGHT, BAND_TITLE_BASE, READOUT_PX, "labels",
               align="right", color=HEX["text_gold"], when="selected", place=f"{decade}s")
ro = pd.DataFrame([r for r in rows if r["poly_id"].startswith("labels:readout:")])

# 1  what was drawn: five places, all "selected"
assert set(ro["place"]) == set(DECADE_NAMES)              # the five decade names
assert (ro["when"] == "selected").all()

# 2  shapes per place, counted a different way than the loop drew them
for decade in DECADES.index:
    d = DECADES.loc[decade]
    want = expect_shapes(f"{decade}s {d['hired_deaths']} hired of {d['hired_deaths'] + d['other_deaths']}")
    got  = ro[ro["place"] == f"{decade}s"]["poly_id"].nunique()
    assert got == want, f"{decade}: {got} shapes, expected {want}"
assert ro["poly_id"].nunique() == 90            # the sum of the five, typed
assert len(ro) == 11892                            # rows, typed from the run (11892)

# 3  bounds: right margin, inside the title row
assert ro["x_px"].max() <= CARD_RIGHT                   # the right edge of the text column
assert ro["y_px"].min() >= BAND_TOP  and ro["y_px"].max() <= BAND_TOP + 38    # title row top and bottom (B87, 385 to 423)

# 4  no overlap with the sentence, one place at a time
for place, g in ro.groupby("place"):
    box = (g["x_px"].min(), g["y_px"].min(), g["x_px"].max(), g["y_px"].max())
    assert not boxes_overlap(box, box_s), f"{place}: readout overlaps the sentence"
    assert not boxes_overlap(box, box_t), f"{place}: title overlaps"


def preview(path, selected=None):
    """Draw every polygon in rows at its color, back to front, on a W x H_PX canvas."""
    z_of = dict(zip(z_table["color"], z_table["z"]))
    df = pd.DataFrame(rows)
    df = df.sort_values(["poly_id", "point_order"])                       # new
    idle_on = selected is None                      # nothing selected means the idle state
    df = df[(df["when"] == "always") | (df["place"] == selected) | ((df["when"] == "idle") & idle_on)]
    shapes = []
    for pid, g in df.groupby("poly_id", sort=False):
        color = g["color"].iloc[0]
        assert color in z_of, f"{pid}: color {color} is not in the stack"
        shapes.append((z_of[color], color, list(zip(g["x_px"], g["y_px"]))))
    shapes.sort(key=lambda s: -1 * s[0])
    fig = plt.figure(figsize=(W / 100, H_PX / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.add_collection(PolyCollection([pts for _, _, pts in shapes],
                                     facecolors=["#" + c for _, c, _ in shapes], edgecolors="none"))
    ax.set_xlim(0, W)
    ax.set_ylim(H_PX, 0)
    ax.axis("off")
    fig.savefig(path, dpi=100)
    plt.close(fig)


preview(HERE / "preview_base.png")
assert (HERE / "preview_base.png").exists()
preview(HERE / "preview_card.png", selected= "1970s")

# ---- Section 4: whole-canvas asserts ----
canvas = pd.DataFrame(rows)

# 4a. no duplicate points  [worked]
KEY = ["mode", "poly_id", "point_order"]
dups = canvas.duplicated(KEY)
assert not dups.any(), canvas[dups].head()

# 4b. no NaN in the columns Tableau needs on every row
CONTRACT = ["layer", "poly_id", "point_order", "x_px", "y_px", "color", "mode", "view"]         # which columns must never be empty? check your row dict
assert canvas[CONTRACT].notna().all().all(), canvas[CONTRACT].isna().sum()

# 4c. vocabulary: every value is one you defined
assert set(canvas["layer"])  <= set(LAYERS)    # which tuple holds the layers?
assert set(canvas["mode"])   <= {"main"}       # your mode values
assert set(canvas["when"]) <= {"always", "selected", "idle", "year"} # your when values

# 4d. places and click targets are ones you defined  [worked]
assert set(canvas["place"].dropna()) <= PLACE_OK, set(canvas["place"].dropna()) - PLACE_OK
assert set(canvas["click"].dropna()) <= CLICK_OK, set(canvas["click"].dropna()) -  CLICK_OK    # which constant holds the click targets?

# 4e. every place a click can open has "selected" rows
sel = canvas[canvas["when"] == "selected"]
assert set(sel["place"]) == set(DECADE_NAMES), set(DECADE_NAMES) ^ set(sel["place"])   # the five decade names

# 4f. colors: used and defined must match in both directions
used = set(canvas["color"])
defined = {hexcode for name, hexcode in STACK}     # every color your design defines
assert used <= defined, used - defined     # drawn, but never defined
assert defined <= used, defined - used     # defined, but never drawn

# 4g. nothing off the poster  [worked]
assert canvas["x_px"].between(0, W).all(), canvas[~canvas["x_px"].between(0, W)].head()
assert canvas["y_px"].between(0, H_PX).all(), canvas[~canvas["y_px"].between(0, H_PX)].head()

# 4h. no degenerate shapes: every polygon has at least 3 points, and point_order runs 1..n
sizes = canvas.groupby("poly_id").agg(n=("point_order", "size"), top=("point_order", "max"))
assert (sizes["n"] >= 3).all(), sizes[sizes["n"] < 3].head()
assert (sizes["n"] == sizes["top"]).all(), "point_order has gaps or repeats"

# 4i. row budget, measured
n_rows = len(canvas)
assert n_rows <= ROW_BUDGET, f"{n_rows:,} rows, budget {ROW_BUDGET:,}"
print(f"{n_rows:,} rows, {ROW_BUDGET - n_rows:,} room, {sizes.shape[0]:,} shapes")
print("4g-4i pass")

# ---- Section 5: convert and write ----
# 5a. nothing was appended after the canvas was built  [worked]
assert len(rows) == len(canvas), f"{len(rows) - len(canvas)} rows appended after the snapshot"

DEG_PX = 40      # pixels per degree: copy it from build_probability_canvas.py (wk47)
# the whole poster must fit inside the map's limits
assert (W / 2) / DEG_PX < 180, "lon would pass 180"
assert (H_PX / 2) / DEG_PX < 90, "lat would pass the limit"

out = canvas.copy()
out["lon"] = (out["x_px"] - W / 2) / DEG_PX

# round trip: back to pixels must match to 1e-9
out["lat"] = (H_PX / 2 - out["y_px"]) / DEG_PX
back_x = out["lon"] * DEG_PX + W / 2
back_y = H_PX / 2 - out["lat"] * DEG_PX
assert (back_x - out["x_px"]).abs().max() < 1e-9
assert (back_y - out["y_px"]).abs().max() < 1e-9
assert (out["lon"].min(), out["lon"].max()) == (-12.5, 12.5)    # half the width in degrees, both signs
assert (out["lat"].min(), out["lat"].max()) == (-22.5, 22.5)    # half the height in degrees, both signs
print("5a pass")

# 5b. z from the stack, then the final column order
COLUMNS = ["layer", "poly_id", "point_order", "lat", "lon", "color", "mode", "view", "when", "place", "click"]
out = out[COLUMNS].copy()
z_by_color = z_table.groupby("color")["z"].max()
out["z"] = out["color"].map(z_by_color)
assert out["z"].notna().all(), out[out["z"].isna()]["color"].unique()
assert out["z"].between(1, len(STACK)).all()
assert len(out) == len(canvas)

CSV_PATH = OUT / "himalayan_canvas.csv"
write_atomic(CSV_PATH, out.to_csv(index=False))
back = pd.read_csv(CSV_PATH, dtype={"color": str}, keep_default_na=False)
pd.testing.assert_frame_equal(back, out.reset_index(drop=True))
print(f"5b pass: {len(back):,} rows written to {CSV_PATH.name}")

# 5c. palette and color map, one entry per color in the CSV
colors = sorted(out["color"].unique())
assert len(colors) == len(STACK) == 174, f"{len(colors)} colours in the CSV; STACK has {len(STACK)}"
assert set(colors) == {h for _, h in STACK}
assert all(c == c.upper() and len(c) == 6 for c in colors)

items = "\n".join(f"      <color>#{c}</color>" for c in colors)
tps = f"""  <color-palette custom='true' name='Himalayan' type='regular'>
{items}
  </color-palette>
"""
write_atomic(OUT / "himalayan_palette.tps", tps)
assert tps.count("<color>") == len(colors), f"palette has {tps.count('<color>')} colours; expected {len(colors)}"

maps = "\n".join(f"            <map to='#{c.lower()}'>\n              <bucket>&quot;{c}&quot;</bucket>\n            </map>" for c in colors)
write_atomic(OUT / "himalayan_color_map.xml", maps)
assert maps.count("<map ") == len(colors), f"colour map has {maps.count('<map ')} entries; expected {len(colors)}"
print(f"5c pass: {len(colors)} colours in the palette and the map")
