# build_probability_canvas.py  (Stage 3: canvas CSV, no analysis)
# 0  CONFIG
import json, sys, math
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
from stage_helpers import write_atomic
from title_glyphs import TitleFont

HERE = Path(__file__).parent
OUT  = Path.home() / "TableauData" / "wk47-probability-words"    # same folder Stage 2 wrote to
HEAD    = json.loads((OUT / "headline.json").read_text())                        # headline.json, in OUT
PHRASES = pd.read_csv(OUT / "phrases.csv", index_col="phrase")   # phrases.csv, in OUT

W, H_PX  = 1000, 1520
DEG_PX   = 40
MARGIN   = 40
N_ROWS   = N_TERMS = 19
ROW_H    = 60
HEADER_H, FOOTER_H = 320, 60
TOOLKIT = HERE.parent / "toolkit"
BARLOW_FILE = TOOLKIT / "fonts" / "BarlowCondensed-Medium.ttf"
ANTON_FILE = TOOLKIT / "fonts" / "Anton-Regular.ttf"

for f in (ANTON_FILE, BARLOW_FILE):
    assert f.exists(), f"font missing: {f}"
    
assert len(PHRASES) == N_TERMS, "wrong number of phrases"
assert PHRASES.index[0] == "Will Happen", "unexpected first phrase"
assert PHRASES.index[-1] == "Almost No Chance", "unexpected last phrase"
assert PHRASES["rank_pair"].tolist() == list(range(1, N_TERMS + 1)), "pairwise ranks are not 1 through 19"
assert HEAD["respondents"] == 5_174, "headline respondent count changed"
assert HEAD["leap"]["from"] == "Could Happen", "headline leap starts at the wrong phrase"
assert HEADER_H + N_ROWS * ROW_H + FOOTER_H == H_PX, "layout does not add up"

def blend(fg_hex, bg_hex, alpha):
    out = ""
    for i in (0, 2, 4):                                   # red, green, blue
        f = int(fg_hex[i:i + 2], 16)
        b = int(bg_hex[i:i + 2], 16)
        out += f"{round((alpha * f) + (b * (1 - alpha))):02X}"
    return out

PALETTE = {"page": "130A2B", "ink": "F4EEFF", "grey": "B6A9D1", "card_body": "1B1140", "marigold": "F6B21B",
           "coral": "FF6B4A", "magenta": "D6246E", "violet": "6C3FC5", "turquoise": "22C7B8"}

assert blend(PALETTE["marigold"], PALETTE["page"], 1) == PALETTE["marigold"]
assert blend(PALETTE["marigold"], PALETTE["page"], 0) == PALETTE["page"]
assert blend(PALETTE["marigold"], PALETTE["page"], .25) == "4C3427"

PAGE = PALETTE["page"]

def ramp(stops, n):
    """n colors in a straight line through the stops, first stop to last."""
    segments = len(stops) - 1
    out = []
    for i in range(n):
        pos = i / (n - 1) * segments    # where step i sits: 0 at the first stop, `segments` at the last
        seg = min(int(pos), segments - 1)    # which segment that is (0 to segments - 1); the final step must not overshoot
        frac = pos - seg    # how far into that segment
        out.append(blend(stops[seg + 1], stops[seg], frac))   # fg, bg: which stop is which?
    return out

RAMP = ramp([PALETTE[k] for k in ("marigold", "coral", "magenta", "violet", "turquoise")], N_TERMS)

assert len(RAMP) == N_TERMS, "wrong number of colors"
assert RAMP[0] == PALETTE["marigold"], "not marigold"
assert RAMP[9] == PALETTE["magenta"], "not magenta"
assert RAMP[-1] == PALETTE["turquoise"], "not turquoise"
assert len(set(RAMP)) == N_TERMS, "not all 19 colors are different"

GLOW_ALPHA = (0.10, 0.22, 0.45)          # outer, middle, inner

def nudge(hex_, k):
    """Same color, blue channel moved by k (invisible, but a different level)."""
    blue = int(hex_[4:6], 16)
    assert 0 <= blue + k <= 255, f"{hex_}: adjusted blue value {blue + k} is outside 0-255"
    return hex_[:4] + f"{blue + k:02X}"

assert nudge("F4EEFF", -1) == "F4EEFE", "nudge did not adjust the blue channel correctly"

UI_BACK  = [("title_shadow", blend("000000", PAGE, 0.5)), ("coin_band", "1D1533"), ("band_sel", blend(PALETTE["violet"], PAGE, 0.25)),
             ("grid_line", blend(PALETTE["grey"], PAGE, 0.18)), ("ref_line", blend(PALETTE["ink"], PAGE, 0.6)), 
             ("bar_outline", nudge(PALETTE["ink"], -7)), ("ghost", "7A3552")]

# card must be the top of the stack
UI_FRONT = [

    ("kicker",      PALETTE["ink"]),
    ("headline",    nudge(PALETTE["ink"], -1)),
    ("head_grey",   PALETTE["grey"]),
    ("strip_label", nudge(PALETTE["grey"], -1)),
    ("strip_note",  nudge(PALETTE["grey"], -2)),
    ("btn_inactive_outline", blend(PALETTE["grey"], PAGE, 0.4)),
    ("btn_inactive_bg", nudge(PALETTE["card_body"], -2)),
    ("btn_active_fill", nudge(PALETTE["marigold"], -2)),
    ("btn_active_text", nudge(PALETTE["card_body"], -9)),
    ("btn_inactive_text", nudge(PALETTE["grey"], -5)),
    ("zone_likely", "F1A252"), 
    ("zone_coin", "EB4F8A"), 
    ("zone_long", "737FCF"), 
    ("hero_cap", nudge(PALETTE["grey"], -7)),
    ("same_text", nudge(PALETTE["ink"], -5)),
    ("same_rule", nudge(PALETTE["grey"], -6)),
    ("hero_dash", nudge(PALETTE["marigold"], -3)),
    ("hero_num", nudge(PALETTE["marigold"], -4)),
    ("tick_label", nudge(PALETTE["grey"], -8)),
    ("bar_tick", nudge(PALETTE["ink"], -6)),
    ("col_head", nudge(PALETTE["grey"], -9)),
    ("ref_text", nudge(PALETTE["ink"], -8)),
    ("card_shadow", blend("000000", PAGE, 0.7)),     # a darkened page color
    ("card_border", blend(PALETTE["violet"], PAGE, 0.6)),   # a tint of an existing color,
    ("card_body",   PALETTE["card_body"]),
    ("card_hit", blend(PALETTE["grey"], PALETTE["card_body"], 0.12)),  # try 0.12        # a few steps off card_body: visible but quiet; try 6
    ("card_divider", blend(PALETTE["grey"], PAGE, 0.3)),       # try 0.3
    ("card_big",    nudge(PALETTE["ink"], -3)),
    ("card_name",   nudge(PALETTE["ink"],  -2)),
    ("card_small",  nudge(PALETTE["grey"], -3)),
    ("card_label",  nudge(PALETTE["grey"], -4)),
    ("card_value",  nudge(PALETTE["ink"],  -4)),
    ("card_close",   nudge(PALETTE["grey"], -10)),             # grey nudges used so far: -1 to -9, so -10
]


STACK = list(UI_BACK)                    # back to front: (element, hex); the roles behind the arcs come first
for g, alpha in enumerate(GLOW_ALPHA):
    for i in range(N_TERMS - 1):
        STACK.append((f"glow{g}_{i}", blend(RAMP[i], PAGE, alpha)))
for i in range(N_TERMS):
    STACK.append((f"core_{i}", RAMP[i]))
LABEL_INK = 0.35                                   # share of ink mixed into the ramp color; tune by eye
for i in range(N_TERMS):
    STACK.append((f"label_{i}", blend(PALETTE["ink"], RAMP[i], LABEL_INK)))     # fg is the light color, bg is the ramp color
STACK.extend(UI_FRONT)                   # the roles on top come last

def linear(c):
    """One channel, 0 to 1, to its linear-light value."""
    if c <= 0.03928:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4

def luminance(hex_):
    """WCAG relative luminance, 0 (black) to 1 (white)."""
    r, g, b = (linear(int(hex_[i:i + 2], 16) / 255) for i in (0, 2, 4))
    return .2126 * r + .7152 * g + .0722 * b
assert linear(0) == 0 and round(linear(1), 6) == 1, "linear() is wrong at the ends"

def contrast(a, b):
    """WCAG contrast ratio between two hex colors, 1 to 21."""
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

UI = dict(UI_FRONT)

assert contrast(UI["btn_active_text"], UI["btn_active_fill"]) >= 4.5, \
    "active button text contrast is below 4.5"
assert contrast(UI["btn_inactive_text"], UI["btn_inactive_bg"]) >= 4.5, \
    "inactive button text contrast is below 4.5"
assert contrast(UI["btn_inactive_outline"], PAGE) >= 2, \
    "inactive button outline contrast against PAGE is below 2"
assert contrast(UI["btn_active_fill"], UI["btn_inactive_bg"]) >= 2, \
    "active and inactive button fills are too similar"
for key in ("likely", "coin", "long"):
    c = contrast(UI[f"zone_{key}"], PAGE)
    assert c >= 4.5, f"zone_{key} contrast is {c:.1f}, expected at least 4.5"
assert contrast(UI["hero_cap"], PAGE) >= 4.5, f"hero_cap contrast is {contrast(UI['hero_cap'], PAGE):.1f}"
assert round(contrast("FFFFFF", "000000"), 1) == 21.0, "contrast helper is wrong"
assert round(contrast("FFFFFF", "FFFFFF"), 1) == 1.0, "identical colors should have a contrast ratio of 1"



EXPECTED_LEVELS = {**{f"glow{g}_": N_TERMS - 1 for g in range(len(GLOW_ALPHA))}, "core_": N_TERMS, "label_": N_TERMS}
for prefix, expected in EXPECTED_LEVELS.items():
    observed = sum(1 for name, _ in STACK if name.startswith(prefix))
    assert observed == expected, f"{prefix}: {observed} levels, expected {expected}"

HEX = dict(STACK)
n_expected_levels = len(UI_BACK) + len(UI_FRONT) + (N_TERMS - 1) * len(GLOW_ALPHA) + 2 * N_TERMS
assert len(STACK) == n_expected_levels, f"STACK has {len(STACK)} levels; expected {n_expected_levels}"
assert PALETTE["marigold"] == HEX["core_0"]
from collections import defaultdict
by_color = defaultdict(list)
for name, hex_ in STACK:
    by_color[hex_].append(name)
clashes = {h: names for h, names in by_color.items() if len(names) > 1}
assert not clashes, f"levels share a color: {clashes}"
assert len({color for _, color in STACK}) == len(STACK), "two layers share a color"
assert contrast(HEX["same_text"], PAGE) >= 4.5 and contrast(HEX["same_text"], HEX["coin_band"]) >= 4.5
assert contrast(HEX["same_rule"], PAGE) >= 3 and contrast(HEX["same_rule"], HEX["coin_band"]) >= 3
assert contrast(HEX["hero_dash"], PAGE) >= 3
assert contrast(HEX["hero_num"], PAGE) >= 4.5
assert 1.3 <= contrast(HEX["grid_line"], PAGE) <= 2.5, f"grid_line contrast is {contrast(HEX['grid_line'], PAGE):.2f}"
assert contrast(HEX["tick_label"], PAGE) >= 4.5, f"tick_label contrast is {contrast(HEX['tick_label'], PAGE):.2f}"
assert contrast(HEX["grid_line"], HEX["coin_band"]) >= 1.2, "grid line vanishes on the coin band"
assert contrast(HEX["bar_tick"], PAGE) >= 4.5, f"bar_tick contrast is {contrast(HEX['bar_tick'], PAGE):.2f}"
assert contrast(HEX["col_head"], PAGE) >= 4.5, f"col_head contrast is {contrast(HEX['col_head'], PAGE):.2f}"
assert contrast(HEX["ref_text"], PAGE) >= 4.5, f"ref_text contrast is {contrast(HEX['ref_text'], PAGE):.2f}"
assert contrast(HEX["ref_line"], PAGE) >= 3, f"ref_line contrast is {contrast(HEX['ref_line'], PAGE):.2f}"
assert contrast(HEX["bar_outline"], PAGE) >= 4.5, f"bar_outline contrast is {contrast(HEX['bar_outline'], PAGE):.2f}"
for key in ("card_name", "card_big", "card_small", "card_label", "card_value", "card_close"):
    assert contrast(HEX[key], HEX["card_body"]) >= 4.5, f"{key} on card_body is {contrast(HEX[key], HEX['card_body']):.2f}"
assert 1.05 <= contrast(HEX["card_hit"], HEX["card_body"]) <= 1.6, f"card_hit vs card_body is {contrast(HEX['card_hit'], HEX['card_body']):.2f}"
assert contrast(HEX["card_divider"], HEX["card_body"]) >= 1.5, "divider is too faint"       # try 1.5
assert contrast(HEX["card_border"], PAGE) >= 1.5, "the card edge vanishes against the page"  # try 1.5

for i in range(N_TERMS):
    assert contrast(HEX[f"label_{i}"], PAGE) >= 4.5, f"label_{i} has contrast {contrast(HEX[f'label_{i}'], PAGE):.1f}"

Z = {name: len(STACK) - i for i, (name, hex_) in enumerate(STACK)}

z_table = pd.DataFrame({"color": [hex_ for name, hex_ in STACK],
                        "z":     [Z [name]for name, hex_ in STACK]})
span = z_table.groupby("color")["z"].agg(["min", "max"])
for color, (lo, hi) in span.iterrows():
    others = z_table[z_table["color"] != color]["z"]
    assert not others.between(lo, hi, inclusive="neither").any(), f"{color} is split"

gaps = PHRASES["gap_strength"]
assert round(gaps["Could Happen"], 4) == 2.0036, "the Could Happen gap is not the Stage 2 leap"
assert gaps.iloc[:-1].notna().all(), "a gap is missing before the last row"
assert pd.isna(gaps.iloc[-1]), "the last phrase should have no gap below it"

# 1 Layout
NAME_PX, BIG_PX, SMALL_PX = 29, 40, 15
ROW_GAP = 6

CREDIT_LEAD, CREDIT_NAME, CREDIT_PX, CREDIT_SHADOW = "Created by ", "Luis Pablo Martínez", 18, 2
CREDIT_LEAD_DROP = 4          # px below the name's baseline; try 3 or 4 if it still looks high

FOOT_PX, FOOT_LEAD, FOOT_TOP_PAD = 12, 16, 10

BODY_TOP, BODY_BOTTOM = HEADER_H, H_PX - FOOTER_H
BODY_H = BODY_BOTTOM - BODY_TOP
assert BODY_H == N_ROWS * ROW_H, f"body is {BODY_H} px; {N_ROWS} rows need {N_ROWS * ROW_H}"

INNER_W = W - 2 * MARGIN

LABEL_X0  = MARGIN

NAME_GAP   = 36     # name's right edge to the dot centre; sketch: 36
DOT_X      = 370    # sketch: 370
ARC_RX_MAX = 230     # widest bulge; sketch: 230
ZONE_W     = 34    # right strip for the zone labels
ZONE_X0    = W - MARGIN - ZONE_W


assert DOT_X + ARC_RX_MAX <= ZONE_X0, "the widest arc runs into the zone strip"
RX_PER_UNIT = ARC_RX_MAX / PHRASES["gap_strength"].max()
assert round(PHRASES["gap_strength"].max() * RX_PER_UNIT, 6) == ARC_RX_MAX, "arc scale does not reach ARC_RX_MAX"

def half_for(rx, ry, wanted):
    """Thickness the arc wants, capped just under the fold limit."""
    limit = min(rx**2 / ry, ry**2 / rx)
    return min(wanted, 0.95 * limit)       # 0.95 keeps clear of the guard's exact edge

assert round(half_for(230, 30, 9), 4) == 3.7174, "wide arc was not capped"
assert half_for(40, 30, 9) == 9, "narrow arc was capped"

def row_y(r):
    """Centre of row r (0 = Will Happen) in pixels."""
    return BODY_TOP + (r * ROW_H) + (ROW_H/2)
assert row_y(0) == BODY_TOP + ROW_H / 2, "first row is not half a row below the body top"
assert row_y(N_TERMS - 1) + ROW_H / 2 == BODY_BOTTOM, "last row does not end at the body bottom"
for r in range(N_TERMS - 1):
    assert row_y(r + 1) - row_y(r) == ROW_H, f"rows {r} and {r + 1} are not {ROW_H} px apart"
        
# 2  HELPERS: reuse from build_us_pop_canvas.py until glyph_helpers.py exists
rows = []                                  # every helper appends dicts here; one DataFrame at the end
LAYERS = ("back", "grid", "band", "data", "text", "cardframe", "cardname", "closebtn", "strip")

def line(key, xs, ys, layer, **cols):
    """Any polygon or path: one row per vertex. poly_id = key; point_order counts from 1."""
    assert layer in LAYERS, f"{key}: unknown layer {layer!r}"
    assert len(xs) == len(ys) >= 1
    cols.setdefault("click", "none")
    cols.setdefault("place", "none")
    for order, (x, y) in enumerate(zip(xs, ys), start=1):
        rows.append(dict(layer=layer, poly_id=key, point_order=order, x_px=x, y_px=y, **cols))

line("test", [0, 10, 10], [0, 0, 10], "back")
assert len(rows) == 3 and rows[0]["point_order"] == 1 and rows[2]["x_px"] == 10
rows.clear()

def rect(key, x0, y0, x1, y1, layer, **cols):
    """Four corners, clockwise from the top-left, as one polygon."""
    line(key, [x0, x1, x1, x0], [y0, y0, y1, y1], layer, **cols)

rect("t", 2, 3, 12, 8, "back")
assert len(rows) == 4
assert (rows[1]["x_px"], rows[1]["y_px"]) == (12, 3)      # top-right
assert (rows[2]["x_px"], rows[2]["y_px"]) == (12, 8)      # bottom-right
rows.clear()

def disc(key, cx, cy, r, layer, n=20, **cols):
    """A circle as n corners."""
    angles = [2 * math.pi * k / n for k in range(n)]
    line(key, [cx + r * math.cos(a) for a in angles], [cy + r * math.sin(a) for a in angles], layer, **cols)

disc("t", 100, 50, 10, "data")
assert len(rows) == 20
assert (min(r["x_px"] for r in rows), max(r["x_px"] for r in rows)) == (90, 110)
rows.clear()

def arc(key, x, y0, y1, rx, half_out, half_in, steps, layer, **cols):
    """Right-bulging half-ellipse with thickness: outer edge out, inner edge back."""

    ry, yc = (y1 - y0) / 2, (y0 + y1) / 2
    assert rx > 0 and ry > 0, f"{key}: arc needs rx > 0 and y1 > y0 (got rx={rx}, y0={y0}, y1={y1})"
    assert half_in <= min(rx**2 / ry, ry**2 / rx), f"{key}: arc is too thick for its shape"
    out, back = [], []
    for i in range(steps + 1):
        t = math.pi * i / steps
        px, py = x + rx * math.sin(t), yc - ry * math.cos(t)
        nx, ny = ry * math.sin(t), -rx * math.cos(t)      # normal = (y', -x')
        n = math.hypot(nx, ny) or 1
        out.append((px + half_out * nx / n, py + half_out * ny / n))
        back.append((px - half_in * nx / n, py - half_in * ny / n))
    pts = out + back[::-1]
    line(key, [p[0] for p in pts], [p[1] for p in pts], layer, **cols)
rows.clear()
arc("t", 100, 50, 150, 40, 3, 3, 16, "data")
assert len(rows) == 34
assert round(max(r["x_px"] for r in rows), 6) == 143
assert round(min(r["x_px"] for r in rows), 6) == 100
assert (round(min(r["y_px"] for r in rows), 6), round(max(r["y_px"] for r in rows), 6)) == (47, 153)

rows.clear()
arc("t", 100, 50, 150, 40, 6, 3, 16, "data")
assert round(max(r["x_px"] for r in rows), 6) == 146  # outer edge at the widest point
assert (round(min(r["y_px"] for r in rows), 6), round(max(r["y_px"] for r in rows), 6)) == (44, 156)

rows.clear()
arc("t", 100, 50, 150, 40, 40, 3, 16, "data")           # huge half_out: must NOT raise

rows.clear()
try:
    arc("t_bad", 100, 50, 150, 40, 3, 40, 16, "data")     # half_out 3, half_in 40
except AssertionError:
    pass
else:
    raise RuntimeError("arc thickness guard did not fire")
rows.clear()

def glyph_rows(font, key, txt, x, base, px, layer, tracking=0.0, align="left", **cols):
    wd = font.width(txt, px, tracking)
    x0 = {"left": x, "right": x - wd, "center": x - wd / 2}[align]
    for rid, pts in font.rings(txt, x0, base, px, tracking):
        line(f"{layer}:{key}:{rid}", [p[0] for p in pts], [p[1] for p in pts], layer, **cols)
        
def stroke_ring(key, pts, half, layer, **cols):
    """Closed ring as one quad per edge, `half` px each side of the edge."""
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length < 1e-9:
            continue                                  # repeated point, no edge
        nx, ny = -dy / length * half, dx / length * half
        line(f"{key}:{i}", [x0 + nx, x1 + nx, x1 - nx, x0 - nx],
                           [y0 + ny, y1 + ny, y1 - ny, y0 - ny], layer, **cols)

stroke_ring("t", [(0, 0), (10, 0), (10, 10), (0, 10)], 1, "back")
assert len({r["poly_id"] for r in rows}) == 4, "a square ring should give one quad per edge"
assert len(rows) == 16, "wrong number of rows"
assert (min(r["x_px"] for r in rows), max(r["x_px"] for r in rows)) == (-1, 11)
rows.clear()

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
pill("t", 100, 140, 50, 10, "data")
assert len(rows) == 2 * (8 + 1), f"pill has {len(rows)} rows; expected {2 * (8 + 1)}"
assert (round(min(r["x_px"] for r in rows), 6), round(max(r["x_px"] for r in rows), 6)) == (100, 140)
assert (round(min(r["y_px"] for r in rows), 6), round(max(r["y_px"] for r in rows), 6)) == (45, 55)
rows.clear()
try:
    pill("t_bad", 100, 105, 50, 10, "data")
except AssertionError:
    pass
else:
    raise RuntimeError("pill width guard did not fire")
rows.clear()

TITLE_FONT = TitleFont(ANTON_FILE, steps=6)           # fewer curve steps, fewer rows
glyph_rows(TITLE_FONT, "t", "I", 100, 200, 68, "text", color="FFFFFF")
BARLOW = TitleFont(BARLOW_FILE, steps=1)
assert len({r["poly_id"] for r in rows}) == 1       # "I" has no counter: one ring
rows.clear()

NAME_FONT, BIG_FONT, SMALL_FONT = BARLOW, BARLOW, BARLOW      # the one place the fonts are chosen


def boxes_overlap(a, b, pad=0):
    """Boxes are (left, top, right, bottom). True if they come within `pad` of each other."""
    return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])

assert boxes_overlap((0, 0, 10, 10), (5, 5, 15, 15))
assert not boxes_overlap((0, 0, 10, 10), (30, 30, 40, 40), pad=5)

# 3  VIEW A: dots and names
DOT_R = 9
TAGS = dict(mode="pairwise", view="pairwise", when="always")

NAME_ROOM = DOT_X - NAME_GAP - MARGIN
widest = max(PHRASES.index, key=lambda n: NAME_FONT.width(n, NAME_PX))
assert NAME_FONT.width(widest, NAME_PX) <= NAME_ROOM, \
    f"{widest!r} is {NAME_FONT.width(widest, NAME_PX):.0f} px wide; room is {NAME_ROOM}"


before = len(rows)
for i, name in enumerate(PHRASES.index):
    y = row_y(i)
    dot_colour  = HEX[f"core_{i}"]      # the pure ramp color, for the dot
    name_colour = HEX[f"label_{i}"]     # the lightened version, for the name
    disc(f"dot:{name}", DOT_X, y, DOT_R, "data",
         color=dot_colour, place=name, click=name, **TAGS)
    glyph_rows(NAME_FONT, f"name_{name}", name, DOT_X - NAME_GAP,
               y + NAME_PX * NAME_FONT.cap / 2,
               NAME_PX, "text", align="right",
               color=name_colour, place=name, click=name, **TAGS)
    
dl = pd.DataFrame(rows[before:])
assert len(dl) == len(rows) - before > 0
assert dl.poly_id.str.startswith(("dot:", "text:name_")).all(), "the loop added a row with an unexpected id"
assert (dl.place == dl.click).all(), "a row's place and click differ"
assert dl.place.isin(PHRASES.index).all(), "a row has a place that is not a phrase"
assert dl.place.nunique() == N_TERMS, "not every phrase got dots and labels"
assert dl.y_px.between(BODY_TOP, BODY_BOTTOM).all(), "something sits outside the body"
assert dl.x_px.between(MARGIN, DOT_X + DOT_R).all(), "something sits outside its column"
assert len(dl[dl.poly_id.str.startswith("dot:")]) == N_TERMS * 20, "duplicated dot"

dots = dl[dl.poly_id.str.startswith("dot:")]
assert dots.groupby("place")["color"].nunique().eq(1).all(), "a dot has more than one color"
assert dots["color"].nunique() == N_TERMS, f"dots use {dots['color'].nunique()} colors, expected {N_TERMS}"

HALF_PER_UNIT = 9 / gaps.max()
before_arcs = len(rows)
    
GLOW_SPREAD = (14, 8, 4)       # outer, middle, inner; shrinking
for i in range(N_TERMS - 1):
    name = PHRASES.index[i]
    gap = gaps.iloc[i]                  # this row's gap, the distance to the row below
    rx = gap * RX_PER_UNIT
    ry = ROW_H / 2
    half = half_for(rx, ry, gap * HALF_PER_UNIT)
    for g, spread in enumerate(GLOW_SPREAD):
        arc(f"arc:{name}:glow{g}", DOT_X, row_y(i), row_y(i + 1), rx,
                half_out=half + spread, half_in=half_for(rx, ry, half + spread), steps=24, layer="data",
                color=HEX[f"glow{g}_{i}"], place=name, click=name, **TAGS)
    arc(f"arc:{name}:core", DOT_X, row_y(i), row_y(i + 1), rx,
            half, half, 24, "data",
            color=HEX[f"core_{i}"], place=name, click=name, **TAGS)
    

al = pd.DataFrame(rows[before_arcs:])
assert al.poly_id.nunique() == (N_TERMS - 1) * (len(GLOW_SPREAD) + 1), f"{al.poly_id.nunique()} arc polygons"
cores = al[al.poly_id.str.endswith(":core")]
assert cores.poly_id.nunique() == N_TERMS - 1, f"{cores.poly_id.nunique()} core arcs, expected {N_TERMS - 1}"
assert al.x_px.max() <= ZONE_X0, f"an arc reaches x = {al.x_px.max():.0f}, past the zone strip at {ZONE_X0}"
assert al.x_px.min() >= DOT_X - 1e-9, f"an arc folds back to x = {al.x_px.min():.2f}, left of the dot column"



# 3  LAYERS (one list of rows each; every row has layer, poly_id, point_order, x, y, color, tip)
HEADLINE_TEXT = "Nineteen words. One ladder."             # placeholder; your Hemingway/Burnett line replaces it
SUBTITLE = f"{HEAD['respondents']:,} people judged 19 phrases head to head. The wider the arch, the bigger the leap."
assert BARLOW.width(SUBTITLE, 24) <=  W - 2 * MARGIN, "subtitle too wide"

TITLE_PX = math.floor(TITLE_FONT.fit([HEADLINE_TEXT], W - 2 * MARGIN, 100))
assert TITLE_FONT.width(HEADLINE_TEXT, TITLE_PX) <= W - 2 * MARGIN, "headline too wide"


# baselines: each one is the previous one plus a gap plus the next line's cap height
KICKER_BASE = 40 + 19 * BARLOW.cap
KICKER = "MAKEOVER MONDAY · WEEK 47 · PROBABILITY WORDS"
SHADOW = max(4, round(TITLE_PX * 0.06))
TITLE_BASE  = KICKER_BASE + 24 + TITLE_PX * TITLE_FONT.cap
SUB_BASE    = TITLE_BASE + SHADOW + 24 + 24 * BARLOW.cap
assert SUB_BASE + 6 < HEADER_H                       # the subtitle's descenders stay above the first panel row
KICK_TRACK = 1.5

FOOT_1 = "Source: TidyTuesday date (2026-03-10), CAPphrase, Kucharski, CC-BY"
assert BARLOW.width(FOOT_1, FOOT_PX) <=  W - 2 * MARGIN, "source line too wide"
FOOT_2 = {"pairwise": "Each arch spans the gap in strength between two neighboring phrases. Strength comes from who wins head-to-head votes.",
          "absolute": "Bar spans the middle half of answers; tick marks the median. An arch is the gap between medians; no arch means the same median."}
for mode, txt in FOOT_2.items():
    assert BARLOW.width(txt, FOOT_PX) <= W - 2 * MARGIN, f"{mode} footnote too wide"

foot_base1 = H_PX - FOOTER_H + FOOT_TOP_PAD + FOOT_PX * BARLOW.cap
foot_base2 = foot_base1 + FOOT_LEAD
assert foot_base2 + 4 < H_PX                                       # the second line stays on the canvas

name_w = TITLE_FONT.width(CREDIT_NAME, CREDIT_PX)
credit_right = W - MARGIN - CREDIT_SHADOW
for mode, txt in FOOT_2.items():
    assert BARLOW.width(txt, FOOT_PX) + 24 + BARLOW.width(CREDIT_LEAD, FOOT_PX) + name_w <= W - 2 * MARGIN, f"credit collides with the {mode} footnote"

lead_base = foot_base2 + CREDIT_LEAD_DROP                    # sit on the shadow's baseline, so the two read as one line

static_from = len(rows)
glyph_rows(BARLOW, "kicker", KICKER, MARGIN, KICKER_BASE, 19, "text", tracking=KICK_TRACK, color=HEX["kicker"])
glyph_rows(TITLE_FONT, "title_shadow", HEADLINE_TEXT, MARGIN + SHADOW, TITLE_BASE + SHADOW, TITLE_PX, "back", color=HEX["title_shadow"])
glyph_rows(TITLE_FONT, "title", HEADLINE_TEXT, MARGIN, TITLE_BASE, TITLE_PX, "text", color=HEX["headline"])
glyph_rows(BARLOW, "sub", SUBTITLE, MARGIN, SUB_BASE, 24, "text", color=HEX["head_grey"])


glyph_rows(BARLOW, "foot1", FOOT_1, MARGIN, foot_base1, FOOT_PX, "text", color=HEX["head_grey"])

glyph_rows(TITLE_FONT, "credit_shadow", CREDIT_NAME, credit_right + CREDIT_SHADOW, foot_base2 + CREDIT_SHADOW, CREDIT_PX, "back", align="right", color=HEX["title_shadow"])
glyph_rows(TITLE_FONT, "credit_name", CREDIT_NAME, credit_right, foot_base2, CREDIT_PX, "text", align="right", color=HEX["headline"])

glyph_rows(BARLOW, "credit_lead", CREDIT_LEAD, credit_right - name_w - 4, lead_base, FOOT_PX, "text", align="right", color=HEX["head_grey"])

ff = pd.DataFrame(rows)
ff = ff[ff.poly_id.str.contains(":foot")]
assert len(ff) > 0
assert ff.y_px.between(H_PX - FOOTER_H, H_PX).all()
assert ff.x_px.between(MARGIN, W - MARGIN).all()

cr = pd.DataFrame(rows); cr = cr[cr.poly_id.str.contains(":credit_")]
assert cr.poly_id.str.contains("credit_shadow").sum() == cr.poly_id.str.contains("credit_name").sum() > 0
assert cr.y_px.between(H_PX - FOOTER_H, H_PX).all() and cr.x_px.between(MARGIN, W - MARGIN).all()

static_to = len(rows)

MODES = ("pairwise", "absolute")
static = rows[static_from:static_to]
for row in static:
    row.update(mode=MODES[0], view=MODES[0], when="always", place="none")
assert len(static) > 0, "the static window is empty"
assert {r["view"] for r in static} == {"pairwise"}, "a static row is not tagged pairwise"
for m in MODES[1:]:
    rows.extend(dict(row, mode=m, view=m) for row in static)
assert len(rows) - static_to == len(static) * (len(MODES) - 1), "wrong number of copied rows"

before_foot2 = len(rows)
for mode in MODES:
    glyph_rows(BARLOW, f"foot2_{mode}", FOOT_2[mode], MARGIN, foot_base2, FOOT_PX, "text",
               color=HEX["head_grey"], mode=mode, view=mode, when="always", place="none")
f2 = pd.DataFrame(rows[before_foot2:])
assert set(f2["mode"]) == set(MODES), f"foot2 modes: {set(f2['mode'])}"
assert f2["view"].eq(f2["mode"]).all(), "a foot2 row's view differs from its mode"
assert set(f2["when"]) == {"always"} and set(f2["layer"]) == {"text"}, "foot2 tags"
assert f2.y_px.between(H_PX - FOOTER_H, H_PX).all() and f2.x_px.between(MARGIN, W - MARGIN).all(), "foot2 leaves the footer"
assert f2.groupby("mode").size().gt(0).all(), "a mode has no foot2 rows"

BTN_H = 44
FREE_TOP, FREE_BOTTOM = SUB_BASE + 6, HEADER_H
BTN_AIR = (FREE_BOTTOM - FREE_TOP - BTN_H) / 2     # equal air above and below
STRIP_TOP = FREE_TOP + BTN_AIR
STRIP_BOTTOM = STRIP_TOP + BTN_H
assert STRIP_BOTTOM + BTN_AIR == FREE_BOTTOM

NOTE_PX = 18
BTN_PX, BTN_PAD, BTN_GAP = 18, 20, 10
BTN_TEXTS = {"pairwise": "Head-to-head rank", "absolute": "What people say (0-100%)"}
STRIP_LABEL = "VIEW BY"
NOTES = {"pairwise": "Most likely first.", "absolute": "Median chance people assign"}
CLICK = "Click a phrase for details"
STRIP_LABEL_PX = 15
STRIP_LABEL_TRACK = 0.18 * STRIP_LABEL_PX 

strip_label_w = BARLOW.width(STRIP_LABEL, STRIP_LABEL_PX, STRIP_LABEL_TRACK)
btn_w = {m: BARLOW.width(t, BTN_PX) + 2 * BTN_PAD for m, t in BTN_TEXTS.items()}
BTN1_X0 = MARGIN + strip_label_w + 16
BTN2_X0 = BTN1_X0 + btn_w["pairwise"] + BTN_GAP
NOTE_X0 = BTN2_X0 + btn_w["absolute"] + 16
click_w = BARLOW.width(CLICK, NOTE_PX)
room = W - MARGIN - NOTE_X0 - click_w - 16
for mode, text in NOTES.items():
    assert BARLOW.width(text, NOTE_PX) <= room, f"{mode} note is {BARLOW.width(text, NOTE_PX):.0f} px; room is {room:.0f}"

before_strip = len(rows)
STRIP_MID  = STRIP_TOP + BTN_H / 2
label_base = STRIP_MID + STRIP_LABEL_PX * BARLOW.cap / 2
note_base  = STRIP_MID + NOTE_PX * BARLOW.cap / 2

for mode in MODES:
    glyph_rows(BARLOW, f"strip_label_{mode}", STRIP_LABEL, MARGIN, label_base, STRIP_LABEL_PX, "strip",
               tracking=STRIP_LABEL_TRACK, color=HEX["strip_label"], mode=mode, view=mode, when="always")
    glyph_rows(BARLOW, f"strip_note_{mode}", NOTES[mode], NOTE_X0, note_base, NOTE_PX, "strip",
               color=HEX["strip_note"], mode=mode, view=mode, when="always")
    glyph_rows(BARLOW, f"strip_click_{mode}", CLICK, W - MARGIN, note_base, NOTE_PX, "strip",
               align="right", color=HEX["strip_note"], mode=mode, view=mode, when="none")
sp = pd.DataFrame(rows[before_strip:])
assert len(sp) > 0, "the strip drew nothing"
assert sp["view"].eq(sp["mode"]).all(), "a strip row's view differs from its mode"
assert set(sp["mode"]) == set(MODES), f"modes drawn: {set(sp['mode'])}"
assert set(sp["when"]) == {"always", "none"}, f"when values: {set(sp['when'])}"
assert sp.y_px.between(STRIP_TOP, STRIP_BOTTOM).all(), "strip text sits outside the strip band"

lab = pd.DataFrame(rows)
lab = lab[lab.poly_id.str.contains("strip_label")]
assert lab.x_px.between(MARGIN, BTN1_X0 - 16).all(), "label x is outside its allowed range"
nt = pd.DataFrame(rows)
nt = nt[nt.poly_id.str.contains("strip_note")]
assert nt.x_px.between(NOTE_X0, W - MARGIN - click_w - 16).all(), "note x is outside its allowed range"
ck = pd.DataFrame(rows)
ck = ck[ck.poly_id.str.contains("strip_click")]
assert ck.x_px.between(W - MARGIN - click_w, W - MARGIN).all(), "click x is outside its allowed range"

BUTTONS = [("pairwise", BTN_TEXTS["pairwise"], BTN1_X0, btn_w["pairwise"]),
           ("absolute", BTN_TEXTS["absolute"], BTN2_X0, btn_w["absolute"])]
BTN_LINE = 1
BTN_N = 12
btn_base = STRIP_MID + BTN_PX * BARLOW.cap / 2

before_btn = len(rows)

for mode, label, x0, w in BUTTONS:
    pill(f"strip_btn_{mode}_active", x0, x0 + w, STRIP_MID, BTN_H, "strip", n=BTN_N,
         color=HEX["btn_active_fill"], mode=mode, view=mode, when="always")
    glyph_rows(BARLOW, f"strip_btn_{mode}_active_text", label, x0 + w /2 , btn_base, BTN_PX, "strip",
               align="center", color=HEX["btn_active_text"], mode=mode, view=mode, when="always")

for mode, label, x0, w in BUTTONS:
    other = next(m for m in MODES if m != mode)
    pill(f"strip_btn_{mode}_inactive_outline", x0, x0 + w, STRIP_MID, BTN_H, "strip", n=BTN_N,
         color=HEX["btn_inactive_outline"], mode=mode, view=other, when="always", click=mode)
    pill(f"strip_btn_{mode}_inactive_bg", x0 + BTN_LINE, x0 + w - BTN_LINE, STRIP_MID, BTN_H - 2 * BTN_LINE, "strip", n=BTN_N,
         color=HEX["btn_inactive_bg"], mode=mode, view=other, when="always", click=mode)
    glyph_rows(BARLOW, f"strip_btn_{mode}_inactive_text", label, x0 + w / 2, btn_base, BTN_PX, "strip",
               align="center", color=HEX["btn_inactive_text"], mode=mode, view=other, when="always", click = mode)

bt = pd.DataFrame(rows[before_btn:])
act = bt[bt.poly_id.str.contains("_active")]
ina = bt[bt.poly_id.str.contains("_inactive")]
assert len(act) > 0 and len(ina) > 0, "a button group is missing"
assert act["view"].eq(act["mode"]).all(), "an active row's view differs from its mode"
assert act["click"].eq("none").all(), "an active button is clickable"
assert ina["view"].ne(ina["mode"]).all(), "an inactive row shows in its own mode"
assert ina["view"].isin(MODES).all(), f"inactive views: {set(ina['view'])}"

clickable = bt[bt["click"] != "none"]
assert clickable.poly_id.str.contains("_inactive").all(), "a clickable row is not an inactive button"
assert clickable["click"].eq(clickable["mode"]).all(), "a click does not switch to the row's own mode"

assert bt.y_px.between(STRIP_TOP - 1e-9, STRIP_BOTTOM + 1e-9).all(), "a button sits outside the strip"
assert bt.x_px.between(BTN1_X0 - 1e-9, BTN2_X0 + btn_w["absolute"] + 1e-9).all(), "a button sits outside its x range"
BTN_N = 12
BTN_PILL_ROWS = 2 * (BTN_N + 1)
btn_shapes = bt[bt.poly_id.str.startswith("strip_btn_")]
assert btn_shapes.poly_id.nunique() == 6, f"{btn_shapes.poly_id.nunique()} button shapes; expected 6 (2 active, 2 outline, 2 background)"
assert (btn_shapes.groupby("poly_id").size() == BTN_PILL_ROWS).all(), f"button shape row counts: {sorted(set(btn_shapes.groupby('poly_id').size()))}; expected {BTN_PILL_ROWS}"

def glyph_rows_up(font, key, txt, cx, cy, px, layer, tracking=0.0, **cols):
    wd  = font.width(txt, px, tracking)
    cap = px * font.cap
    for rid, pts in font.rings(txt, -wd / 2, 0, px, tracking):      # flat text, centred on x = 0, baseline y = 0
        xs = [cx + (y + cap / 2) for x, y in pts]                         # screen x comes from the flat y
        ys = [cy - x for x, y in pts]                        # text direction (flat x) now runs up the screen
        line(f"{layer}:{key}:{rid}", xs, ys, layer, **cols)


before_t = len(rows)
glyph_rows_up(BARLOW, "t", "AB", 100, 200, 20, "text", color="FFFFFF")
t = pd.DataFrame(rows[before_t:])
tx, ty = t.x_px, t.y_px
wd, cap = BARLOW.width("AB", 20), 20 * BARLOW.cap
assert round(max(tx) - min(tx), 6) == round(cap, 6), f"label is {max(tx) - min(tx):.2f} px wide, cap height is {cap:.2f}"
mid_x, mid_y = (max(tx) + min(tx)) / 2, (max(ty) + min(ty)) / 2
assert round(mid_x, 6) == 100, f"label is centred on x = {mid_x:.2f}, expected 100"
assert 0.9 * wd <= max(ty) - min(ty) <= wd + 1e-9, \
    f"label is {max(ty) - min(ty):.2f} px tall, text width is {wd:.2f}"
assert abs(mid_y - 200) < 1.5, f"label is centred on y = {mid_y:.2f}, expected 200"
del rows[before_t:]
assert len(rows) == before_t, "test rows were not removed"

ZONES = [("LIKELY", 0, 7, "likely"), ("COIN FLIP", 8, 11, "coin"), ("LONG SHOT", 12, 18, "long")]
ZONE_PX = 22
ZONE_TRACK, ZONE_PAD = 0.18 * ZONE_PX, ROW_H / 2
ZONE_CAP = ZONE_PX * BARLOW.cap
ZONE_RULE_W, ZONE_RULE_GAP, ZONE_RULE_TRIM = 3, 12, 2
ZONE_RULE_X1 = W - MARGIN
ZONE_RULE_X0 = ZONE_RULE_X1 - ZONE_RULE_W
ZONE_CX      = ZONE_RULE_X0 - ZONE_RULE_GAP - ZONE_CAP / 2
assert ZONE_CAP + ZONE_RULE_GAP + ZONE_RULE_W <= ZONE_W, "label + gap + rule do not fit the strip"

covered = [r for _, first, last, _ in ZONES for r in range(first, last + 1)]
assert covered == list(range(19)), f"zones cover rows {covered}, expected 0-18 once each"
assert ZONE_CAP <= ZONE_W - 8, f"zone cap {ZONE_CAP:.1f} px leaves under 8 px of the {ZONE_W} px strip"
for key in ("likely", "coin", "long"):
    c = contrast(UI[f"zone_{key}"], PAGE)
    assert c >= 4.5, f"zone_{key} contrast is {c:.1f}, expected at least 4.5"

before_zone = len(rows)
for text, first, last, key in ZONES:
    cy = (row_y(first) + row_y(last)) / 2
    glyph_rows_up(BARLOW, f"zone_{text}", text, ZONE_CX, cy, ZONE_PX, "text",
                  mode="pairwise", view="pairwise", tracking=ZONE_TRACK,
                  color=HEX[f"zone_{key}"], place="none", click="none", when="none")
    rect(f"zone_rule_{key}", ZONE_RULE_X0, row_y(first) - ROW_H / 2 + ZONE_RULE_TRIM,
         ZONE_RULE_X1, row_y(last) + ROW_H / 2 - ZONE_RULE_TRIM, "text",
         color=HEX[f"zone_{key}"], mode="pairwise", view="pairwise", when="none")
zt = pd.DataFrame(rows[before_zone:])
zl = zt[zt.poly_id.str.startswith("text:zone_")]       # labels
zrl = zt[zt.poly_id.str.startswith("zone_rule_")]      # rules
assert zrl.poly_id.nunique() == len(ZONES), f"{zrl.poly_id.nunique()} rule polygons, expected {len(ZONES)}"
for text, first, last, key in ZONES:          # loop 2: check
    zr = zt[zt.poly_id.str.startswith(f"text:zone_{text}:")]
    assert len(zr) > 0, f"no rows found for {text}"
    extent = zr.y_px.max() - zr.y_px.min()
    room_z = (last - first + 1) * ROW_H
    assert extent + 2 * ZONE_PAD <= room_z, \
        f"{text}: label {extent:.1f} px + padding {2 * ZONE_PAD:.1f} > zone {room_z:.1f}"

    rl = zrl[zrl.poly_id == f"zone_rule_{key}"]
    assert len(rl) > 0, f"no rule rows for {key}"
    y_lo = row_y(first) - ROW_H / 2 + ZONE_RULE_TRIM
    y_hi = row_y(last)  + ROW_H / 2 - ZONE_RULE_TRIM
    assert (round(rl.y_px.min(), 6), round(rl.y_px.max(), 6)) == (round(y_lo, 6), round(y_hi, 6)), \
        f"{key} rule y runs {rl.y_px.min():.2f} to {rl.y_px.max():.2f}, expected {y_lo:.2f} to {y_hi:.2f}"
    assert (round(rl.x_px.min(), 6), round(rl.x_px.max(), 6)) == (ZONE_RULE_X0, ZONE_RULE_X1), \
        f"{key} rule x runs {rl.x_px.min():.2f} to {rl.x_px.max():.2f}, expected {ZONE_RULE_X0} to {ZONE_RULE_X1}"

assert ZONE_CX - ZONE_CAP / 2 > al.x_px.max(), \
    f"zone text starts at x = {ZONE_CX - ZONE_CAP / 2:.1f}, arcs reach x = {al.x_px.max():.1f}"
OVERSHOOT = 0.5      # px; round letters poke past the cap line and baseline
assert zl.x_px.between(ZONE_CX - ZONE_CAP / 2 - OVERSHOOT, ZONE_RULE_X0 - ZONE_RULE_GAP + OVERSHOOT).all(), \
    f"zone x runs {zl.x_px.min():.2f} to {zl.x_px.max():.2f}, expected {ZONE_RULE_X0 - ZONE_RULE_GAP} +/- {OVERSHOOT}"
assert set(zt["mode"]) == {"pairwise"}, f"zone modes: {set(zt['mode'])}"
assert set(zt["view"]) == {"pairwise"}, f"zone views: {set(zt['view'])}"

HERO_TEXT = f"{HEAD['leap']['strength']:.1f}"
assert HERO_TEXT == "2.0", f"hero reads {HERO_TEXT!r}, expected '2.0'"


hero_row = list(PHRASES.index).index(HEAD["leap"]["from"])     # derived, not hard-coded 11
hero_cy  = (row_y(hero_row) + row_y(hero_row + 1)) / 2
assert PHRASES.index[hero_row + 1] == HEAD["leap"]["to"], \
    f"row below {HEAD['leap']['from']!r} is {PHRASES.index[hero_row + 1]!r}, expected {HEAD['leap']['to']!r}"
hero_arcs = al[al.poly_id.str.startswith(f"arc:{HEAD['leap']['from']}:")]
assert not hero_arcs.empty, "no arc rows found for the headline leap"
HERO_ARC_RIGHT = hero_arcs.x_px.max()
HERO_X0 = HERO_ARC_RIGHT + 24           # must clear the arc tip + its widest glow
HERO_GAP_R = 16
HERO_ROOM = ZONE_X0 - HERO_GAP_R - HERO_X0
HERO_PX_MAX = TITLE_PX      
HERO_PX = math.floor(TITLE_FONT.fit([HERO_TEXT], 0.65 * HERO_ROOM, HERO_PX_MAX))
HERO_CAP_H     = HERO_PX * TITLE_FONT.cap     # cap height of the number; no floor, keep the exact value
HERO_CAPTION_PX = 14                          # size of the caption text
hero_w = TITLE_FONT.width(HERO_TEXT, HERO_PX)
assert hero_w <= HERO_ROOM, f"hero is {hero_w:.0f} px wide, room is {HERO_ROOM:.0f}"



HERO_CAPTION_LINES = ("BIGGEST LEAP", "COULD HAPPEN TO UNLIKELY")
HERO_CAP_TRACK = 0.14 * HERO_CAPTION_PX
HERO_CAP_LEAD  =  1.3 * HERO_CAPTION_PX                      # baseline to baseline; start near 1.3 * HERO_CAPTION_PX
HERO_GAP_V   = 12                        # px between number and caption; try 8 to 12

for ln in HERO_CAPTION_LINES:
    ln_w = BARLOW.width(ln, HERO_CAPTION_PX, HERO_CAP_TRACK)
    assert ln_w <= HERO_ROOM, f"{ln!r} is {ln_w:.0f} px wide, room is {HERO_ROOM:.0f}"
missing = sorted({c for c in "".join(HERO_CAPTION_LINES) if ord(c) not in BARLOW.cmap})
assert not missing, f"BARLOW has no glyph for {missing} in the hero caption"
block_h  = (HERO_CAP_H + HERO_GAP_V + HERO_CAPTION_PX * BARLOW.cap
            + (len(HERO_CAPTION_LINES) - 1) * HERO_CAP_LEAD)
num_base = hero_cy - block_h / 2 + HERO_CAP_H
cap_base = num_base + HERO_GAP_V + HERO_CAPTION_PX * BARLOW.cap

before_hero = len(rows)
glyph_rows(TITLE_FONT, "hero_num", HERO_TEXT, HERO_X0, num_base, HERO_PX, "text",
           color=HEX["hero_num"], mode="pairwise", view="pairwise", when="none")
for j, ln in enumerate(HERO_CAPTION_LINES):
    glyph_rows(BARLOW, f"hero_cap_{j}", ln, HERO_X0, cap_base + j * HERO_CAP_LEAD,
               HERO_CAPTION_PX, "text", tracking=HERO_CAP_TRACK,
               color=HEX["hero_cap"], mode="pairwise", view="pairwise", when="none")
hr = pd.DataFrame(rows[before_hero:])

assert hr.x_px.between(HERO_X0 - OVERSHOOT, ZONE_X0 - HERO_GAP_R).all(), \
    f"hero x runs {hr.x_px.min():.1f} to {hr.x_px.max():.1f}"

Y_SLACK = 2
assert hr.y_px.between(
    hero_cy - block_h / 2 - Y_SLACK,
    hero_cy + block_h / 2 + Y_SLACK,
).all(), f"hero y runs {hr.y_px.min():.1f} to {hr.y_px.max():.1f}"

assert set(hr["mode"]) == {"pairwise"}, f"hero modes: {set(hr['mode'])}"
assert set(hr["view"]) == {"pairwise"}, f"hero views: {set(hr['view'])}"
assert set(hr["when"]) == {"none"}, f"hero when tags: {set(hr['when'])}"
assert set(hr["place"]) == {"none"}, f"hero place tags: {set(hr['place'])}"
assert set(hr["click"]) == {"none"}, f"hero click tags: {set(hr['click'])}"

DASH_H, DASH_GAP_L, DASH_GAP_R, DASH_MIN = 3, 6, 8, 12     # px; gap from arc tip, gap to the number, shortest visible dash
core_right = hero_arcs[hero_arcs.poly_id.str.endswith(":core")].x_px.max()     # core only, not the glow
assert pd.notna(core_right), "no core arc rows found for the hero leap"
DASH_X0 = core_right + DASH_GAP_L
DASH_X1 = HERO_X0 - DASH_GAP_R
assert DASH_X1 - DASH_X0 >= DASH_MIN, f"dash is {DASH_X1 - DASH_X0:.1f} px long; expected at least {DASH_MIN}"
assert DASH_X1 < HERO_X0, f"dash ends at {DASH_X1:.1f}; the number starts at {HERO_X0:.1f}"
assert DASH_X0 > core_right, f"dash starts at {DASH_X0:.1f}; the arc tip is at {core_right:.1f}"

before_dash = len(rows)
rect("hero_dash", DASH_X0, hero_cy - DASH_H / 2, DASH_X1, hero_cy + DASH_H / 2, "text",
     color=HEX["hero_dash"], mode="pairwise", view="pairwise", when="none")
hd = pd.DataFrame(rows[before_dash:])

assert len(hd) == 4, f"dash has {len(hd)} rows; expected 4"

x_range_dash = (round(hd.x_px.min(), 6), round(hd.x_px.max(), 6))
expected_x_dash = (round(DASH_X0, 6), round(DASH_X1, 6))
assert x_range_dash == expected_x_dash, f"dash x range {x_range_dash}; expected {expected_x_dash}"

y_range_dash = (round(hd.y_px.min(), 6), round(hd.y_px.max(), 6))
expected_y_dash = (round(hero_cy - DASH_H / 2, 6), round(hero_cy + DASH_H / 2, 6))
assert y_range_dash == expected_y_dash, f"dash y range {y_range_dash}; expected {expected_y_dash}"
assert set(hd["mode"]) == {"pairwise"}, f"dash modes: {set(hd['mode'])}"
assert set(hd["layer"]) == {"text"}, f"dash layer: {set(hd['layer'])}"
assert set(hd["view"]) == {"pairwise"}, f"dash view: {set(hd['view'])}"
assert set(hd["when"]) == {"none"}, f"dash when: {set(hd['when'])}"


BAND_X0 = MARGIN - 10
BAND_X1 = ZONE_X0

_, first, last, _ = next(z for z in ZONES if z[3] == "coin")
band_y0 = row_y(first) - ROW_H / 2
band_y1 = row_y(last)  + ROW_H / 2

before_band = len(rows)
rect("coin_band", BAND_X0, band_y0, BAND_X1, band_y1, "band",
     color=HEX["coin_band"], mode="pairwise", view="pairwise", when="always")
bn = pd.DataFrame(rows[before_band:])

assert len(bn) == 4, f"coin band has {len(bn)} rows; expected 4"

x_range = (round(bn.x_px.min(), 6), round(bn.x_px.max(), 6))
expected_x = (round(BAND_X0, 6), round(BAND_X1, 6))
assert x_range == expected_x, f"coin band x range {x_range}; expected {expected_x}"

y_range = (round(bn.y_px.min(), 6), round(bn.y_px.max(), 6))
expected_y = (round(band_y0, 6), round(band_y1, 6))
assert y_range == expected_y, f"coin band y range {y_range}; expected {expected_y}"

assert set(bn["mode"]) == {"pairwise"}, f"coin band modes: {set(bn['mode'])}"
assert set(bn["view"]) == {"pairwise"}, f"coin band views: {set(bn['view'])}"
assert set(bn["when"]) == {"always"}, f"coin band when tags: {set(bn['when'])}"
assert set(bn["layer"]) == {"band"}, f"coin band layers: {set(bn['layer'])}"

ghost_contrast = contrast(HEX["ghost"], HEX["coin_band"])
assert ghost_contrast >= 1.3, f"ghost/coin-band contrast is {ghost_contrast:.2f}; expected at least 1.3"

GHOST_TEXT = f"{HEAD['about_even']['median']:.0f}/{100 - HEAD['about_even']['median']:.0f}"
names = list(PHRASES.index)
ghost_top = names.index("Better than Even")   # row 6
ghost_bot = names.index("May Happen")         # row 9
ghost_cy  = (row_y(ghost_top) + row_y(ghost_bot)) / 2
assert ghost_bot - ghost_top == 3, f"rows {ghost_top} and {ghost_bot} are {ghost_bot - ghost_top} apart, expected 3"
assert abs(ghost_cy - (row_y(7) + row_y(8)) / 2) < 1e-6, f"ghost_cy {ghost_cy} is not on the 7|8 seam"
assert GHOST_TEXT == "50/50", f"ghost reads {GHOST_TEXT!r}, expected '50/50'"

GHOST_FONT   = TitleFont(ANTON_FILE, steps=8)     # smoother curves than steps=2, only for the ghost
GHOST_STROKE = 1.2                                # half-width in px; the line is twice this
GHOST_H      = (ghost_bot - ghost_top) * ROW_H    # 180: row 6 centre to row 9 centre
GHOST_PX     = GHOST_H / GHOST_FONT.cap
ghost_w      = GHOST_FONT.width(GHOST_TEXT, GHOST_PX)
GHOST_X0     = (ZONE_X0 - 16) - ghost_w           # right edge on the hero's right limit
ghost_base   = row_y(ghost_bot)
assert GHOST_X0 >= DOT_X + DOT_R + 20, f"ghost starts at x = {GHOST_X0:.0f}, too close to the dots"

before_ghost = len(rows)
for rid, pts in GHOST_FONT.rings(GHOST_TEXT, GHOST_X0, ghost_base, GHOST_PX, 0):
    stroke_ring(f"ghost:{rid}", pts, GHOST_STROKE, "back",
                color=HEX["ghost"], mode="pairwise", view="pairwise", when="always")
gh = pd.DataFrame(rows[before_ghost:])
GHOST_Y_SLACK = 4        # px; round zeros and the slash overshoot the cap line and baseline
assert len(gh) > 0 and len(gh) % 4 == 0, f"ghost has {len(gh)} rows; expected whole quads of 4"
assert gh.y_px.between(row_y(ghost_top) - GHOST_Y_SLACK - GHOST_STROKE,
                       row_y(ghost_bot) + GHOST_Y_SLACK + GHOST_STROKE).all(), \
    f"ghost y runs {gh.y_px.min():.2f} to {gh.y_px.max():.2f}, expected {row_y(ghost_top)} to {row_y(ghost_bot)} +/- {GHOST_Y_SLACK + GHOST_STROKE}"
assert gh.x_px.between(GHOST_X0 - GHOST_STROKE, ZONE_X0 - 16 + GHOST_STROKE).all(), \
    f"ghost x runs {gh.x_px.min():.2f} to {gh.x_px.max():.2f}, expected {GHOST_X0:.2f} to {ZONE_X0 - 16}"
assert set(gh["layer"]) == {"back"}, f"ghost layers: {set(gh['layer'])}"
assert set(gh["mode"]) == {"pairwise"}, f"ghost modes: {set(gh['mode'])}"
assert set(gh["view"]) == {"pairwise"}, f"ghost views: {set(gh['view'])}"
assert set(gh["when"]) == {"always"}, f"ghost when tags: {set(gh['when'])}"
assert 1.3 <= contrast(HEX["ghost"], PAGE) <= 3

SAME = [("Likely", "Probable"), ("Might Happen", "Could Happen"), ("Improbable", "Remote Chance")]
SAME_TEXT, SAME_PX = "≈ SAME IDEA", 15
SAME_TRACK = 0.06 * SAME_PX
SAME_RULE_LEN, SAME_RULE_GAP, SAME_GAP_L = 28, 8, 16        # leader length, leader-to-text, clearance from arcs

missing = sorted({c for c in SAME_TEXT if ord(c) not in BARLOW.cmap})
assert not missing, f"BARLOW has no glyph for {missing} in SAME_TEXT"

SAME_SEAMS = []
for first, second in SAME:
    a = names.index(first)
    assert names.index(second) == a + 1, f"{second!r} is not directly below {first!r}"
    SAME_SEAMS.append((a, (row_y(a) + row_y(a + 1)) / 2))                     # seam y: midpoint of rows a and a + 1
    assert not al[al.poly_id.str.startswith(f"arc:{first}:")].empty, f"no arc rows for {first!r}"

SAME_X0  = max(al[al.poly_id.str.startswith(f"arc:{first}:")].x_px.max() for first, _ in SAME) + SAME_GAP_L
SAME_TX0 = SAME_X0 + SAME_RULE_LEN + SAME_RULE_GAP                      # leader length, leader-to-text gap
SAME_W   = BARLOW.width(SAME_TEXT, SAME_PX, SAME_TRACK)
SAME_CAP = SAME_PX * BARLOW.cap

hero_box  = (HERO_X0, hero_cy - block_h / 2, ZONE_X0 - HERO_GAP_R, hero_cy + block_h / 2)
ghost_box = (GHOST_X0, row_y(ghost_top), ZONE_X0 - 16, row_y(ghost_bot))
assert SAME_TX0 + SAME_W <= ZONE_CX - ZONE_CAP / 2 - 8, "SAME label runs into the zone labels"

before_same = len(rows)
for a, y in SAME_SEAMS:
    box = (SAME_X0, y - SAME_CAP / 2, SAME_TX0 + SAME_W, y + SAME_CAP / 2)
    assert not boxes_overlap(box, hero_box, pad=8), f"SAME label at row {a} hits the hero"
    assert not boxes_overlap(box, ghost_box, pad=8), f"SAME label at row {a} hits the ghost"
    rect(f"same_rule_{a}", SAME_X0, y - 0.5, SAME_X0 + SAME_RULE_LEN, y + 0.5, "text",
         color=HEX["same_rule"], mode="pairwise", view="pairwise", when="none")
    glyph_rows(BARLOW, f"same_{a}", SAME_TEXT, SAME_TX0, y + SAME_CAP / 2, SAME_PX, "text",
               tracking=SAME_TRACK, color=HEX["same_text"],
               mode="pairwise", view="pairwise", when="none")
sm = pd.DataFrame(rows[before_same:])

same_rules = sm[sm.poly_id.str.startswith("same_rule_")]
same_text = sm[sm.poly_id.str.startswith("text:same_")]

for a, y in SAME_SEAMS:
    rule = same_rules[same_rules.poly_id == f"same_rule_{a}"]
    assert len(rule) == 4, f"same_rule_{a}: observed {len(rule)} rows; expected 4"

    observed_rule = (
        (round(rule.x_px.min(), 6), round(rule.x_px.max(), 6)),
        (round(rule.y_px.min(), 6), round(rule.y_px.max(), 6)),
    )
    expected_rule = (
        (round(SAME_X0, 6), round(SAME_X0 + SAME_RULE_LEN, 6)),
        (round(y - 0.5, 6), round(y + 0.5, 6)),
    )
    assert observed_rule == expected_rule, \
        f"same_rule_{a}: observed extents {observed_rule}; expected {expected_rule}"

    text = same_text[same_text.poly_id.str.startswith(f"text:same_{a}:")]
    expected_x = (SAME_TX0 - OVERSHOOT, SAME_TX0 + SAME_W + OVERSHOOT)
    expected_y = (
        y - SAME_CAP / 2 - OVERSHOOT,
        y + SAME_CAP / 2 + OVERSHOOT,
    )
    assert (
        len(text) > 0
        and text.x_px.between(*expected_x).all()
        and text.y_px.between(*expected_y).all()
    ), (
        f"same_{a}: observed {len(text)} text rows, "
        f"x {text.x_px.min():.2f}–{text.x_px.max():.2f}, "
        f"y {text.y_px.min():.2f}–{text.y_px.max():.2f}; "
        f"expected x {expected_x}, y {expected_y}"
    )

expected_tags = {
    "mode": {"pairwise"},
    "view": {"pairwise"},
    "when": {"none"},
    "layer": {"text"},
}
observed_tags = {col: set(sm[col]) for col in expected_tags}
assert observed_tags == expected_tags, \
    f"SAME tags observed {observed_tags}; expected {expected_tags}"

# 4 VIEW B: what people say (0-100%)

med, p25, p75, gm = PHRASES["median"], PHRASES["p25"], PHRASES["p75"], PHRASES["gap_median"]
assert ((p25 <= med) & (med <= p75)).all(), "a phrase has p25 > median or median > p75"
assert med.is_monotonic_decreasing, "medians do not fall down the pairwise order"
assert ((med - med.shift(-1)).iloc[:-1] == gm.iloc[:-1]).all(), "gap_median is not the median difference"
assert pd.isna(gm.iloc[-1]) and (gm.iloc[:-1] >= 0).all()
assert (p25["Realistic Possibility"], p75["Realistic Possibility"]) == (HEAD["realistic"]["p25"], HEAD["realistic"]["p75"])

ZERO_PAIRS = [i for i in range(N_TERMS - 1) if gm.iloc[i] == 0]
assert len(ZERO_PAIRS) == 7, f"{len(ZERO_PAIRS)} equal-median pairs; expected 7"
assert (N_TERMS - 1) - len(ZERO_PAIRS) == 11


AXIS_X1 = ZONE_X0 - 3                 # small pad
AXIS_W  = 240                           # about 230-240
AXIS_X0 = AXIS_X1 - AXIS_W
def x_pct(v): return AXIS_X0 + v / 100 * AXIS_W
BAR_H, TICK_W, TICK_OVER = 10, 2, 4
BAR_MIN_W = BAR_H

before_bars = len(rows)
for i, name_b in enumerate(PHRASES.index):
    x_lo, x_hi, x_med = x_pct(p25.iloc[i]), x_pct(p75.iloc[i]), x_pct(med.iloc[i])
    if x_hi - x_lo < BAR_MIN_W:                  # near-point bars widen about their midpoint
        mid = (x_lo + x_hi) / 2
        x_lo, x_hi = mid - BAR_MIN_W / 2, mid + BAR_MIN_W / 2
    if x_hi > AXIS_X1:                           # <- new: pull back inside the axis
        x_lo, x_hi = AXIS_X1 - BAR_MIN_W, AXIS_X1
    if x_lo < AXIS_X0:
        x_lo, x_hi = AXIS_X0, AXIS_X0 + BAR_MIN_W
    pill(f"bar:{name_b}", x_lo, x_hi, row_y(i), BAR_H, "data", color=HEX[f"core_{i}"],
         place=name_b, click=name_b, mode="absolute", view="absolute", when="always")
    rect(f"tick:{name_b}", x_med - TICK_W / 2, row_y(i) - BAR_H / 2 - TICK_OVER, x_med + TICK_W / 2, row_y(i) + BAR_H / 2 + TICK_OVER, "text",
         color=HEX["bar_tick"], place=name_b, click=name_b, mode="absolute", view="absolute", when="always")
bb = pd.DataFrame(rows[before_bars:])

BAR_ROWS, TICK_ROWS = 2 * (8 + 1), 4
bars  = bb[bb.poly_id.str.startswith("bar:")]
ticks = bb[bb.poly_id.str.startswith("tick:")]
assert len(bars)  == N_TERMS * BAR_ROWS,  f"bars: observed {len(bars)} rows; expected {N_TERMS * BAR_ROWS}"
assert len(ticks) == N_TERMS * TICK_ROWS, f"ticks: observed {len(ticks)} rows; expected {N_TERMS * TICK_ROWS}"
assert len(bb) == len(bars) + len(ticks), "bb holds a row that is neither bar nor tick"

for i, name_b in enumerate(PHRASES.index):
    b = bars[bars.poly_id == f"bar:{name_b}"]
    t = ticks[ticks.poly_id == f"tick:{name_b}"]
    x_med = x_pct(med.iloc[i])

    expected_bar_y = (round(row_y(i) - BAR_H / 2, 6), round(row_y(i) + BAR_H / 2, 6))
    observed_bar_y = (round(b.y_px.min(), 6), round(b.y_px.max(), 6))
    assert observed_bar_y == expected_bar_y, f"{name_b}: bar y observed {observed_bar_y}; expected {expected_bar_y}"

    expected_tick_y = (round(row_y(i) - BAR_H / 2 - TICK_OVER, 6), round(row_y(i) + BAR_H / 2 + TICK_OVER, 6))  # bar half-height plus TICK_OVER
    observed_tick_y = (round(t.y_px.min(), 6), round(t.y_px.max(), 6))
    assert observed_tick_y == expected_tick_y, f"{name_b}: tick y observed {observed_tick_y}; expected {expected_tick_y}"

    expected_tick_x = (round(x_med - TICK_W / 2, 6), round(x_med + TICK_W / 2, 6))  # x_med -/+ half the tick width
    observed_tick_x = (round(t.x_px.min(), 6), round(t.x_px.max(), 6))
    assert observed_tick_x == expected_tick_x, f"{name_b}: tick x observed {observed_tick_x}; expected {expected_tick_x}"

    assert b.x_px.min() >= AXIS_X0 - 1e-9 and b.x_px.max() <= AXIS_X1 + 1e-9, f"{name_b}: bar leaves the axis"
    assert b.x_px.min() - 1e-9 <= x_med <= b.x_px.max() + 1e-9, f"{name_b}: median tick sits outside its bar"

assert bb.x_px.max() < ZONE_CX - ZONE_CAP / 2, f"bars/ticks reach x = {bb.x_px.max():.1f}; zone labels start at {ZONE_CX - ZONE_CAP / 2:.1f}"
assert (bb.place == bb.click).all() and bb.place.isin(PHRASES.index).all()
expected_tags = {"mode": {"absolute"}, "view": {"absolute"}, "when": {"always"}}
observed_tags = {c: set(bb[c]) for c in expected_tags}
assert observed_tags == expected_tags, f"bb tags observed {observed_tags}; expected {expected_tags}"
assert set(bars["layer"]) == {"data"} and set(ticks["layer"]) == {"text"}, \
    f"layers: bars {set(bars['layer'])}, ticks {set(ticks['layer'])}"


ARC_B_RX_MAX = 190                        # the 20-point gap; sketch reads about 190
ARC_HALF_MAX = 9                          # core half-thickness cap, as in View A
LABEL_B_PX   = 15
LABEL_W      = BARLOW.width("100%", LABEL_B_PX)      # widest value label
LABEL_GAP_L, LABEL_GAP_R = 8, 8           # arc glow to label; label to axis
arc_b_right = DOT_X + ARC_B_RX_MAX + ARC_HALF_MAX + max(GLOW_SPREAD)
need = arc_b_right + LABEL_GAP_L + LABEL_W + LABEL_GAP_R
assert need <= AXIS_X0, f"arcs + labels reach x = {need:.1f}; the axis starts at {AXIS_X0}"
assert round(x_pct(50), 6) == round((AXIS_X0 + AXIS_X1) / 2, 6), "50% is not the axis midpoint"

before_labels = len(rows)
assert (med % 1 == 0).all(), "a median is not a whole number, so its label would be rounded"
for i, name_b in enumerate(PHRASES.index):
    glyph_rows(BARLOW, f"val_{name_b}", f"{med.iloc[i]:.0f}%", AXIS_X0 - LABEL_GAP_R, row_y(i) + LABEL_B_PX * BARLOW.cap / 2,
               LABEL_B_PX, "text", align="right", color=HEX[f"label_{i}"],
               place=name_b, click=name_b, mode="absolute", view="absolute", when="always")
vl = pd.DataFrame(rows[before_labels:])
assert vl.poly_id.str.startswith("text:val_").all(), \
    "value-label rows include an unexpected polygon ID"
assert vl.place.nunique() == N_TERMS, \
    f"value labels cover {vl.place.nunique()} phrases; expected {N_TERMS}"

right_limit = AXIS_X0 - LABEL_GAP_R + OVERSHOOT
assert vl.x_px.max() <= right_limit, \
    f"value labels reach x={vl.x_px.max():.2f}; expected at most {right_limit:.2f}"

left_limit = arc_b_right + LABEL_GAP_L
assert vl.x_px.min() >= left_limit, \
    f"value labels start at x={vl.x_px.min():.2f}; expected at least {left_limit:.2f}"

assert vl.y_px.between(BODY_TOP, BODY_BOTTOM).all(), \
    f"value-label y range is {vl.y_px.min():.2f}–{vl.y_px.max():.2f}; expected {BODY_TOP}–{BODY_BOTTOM}"

assert vl.place.eq(vl.click).all(), "value-label place and click tags differ"
assert set(vl["mode"]) == {"absolute"}, f"value-label modes: {set(vl['mode'])}"
assert set(vl["view"]) == {"absolute"}, f"value-label views: {set(vl['view'])}"
assert set(vl["when"]) == {"always"}, f"value-label when tags: {set(vl['when'])}"
assert set(vl["layer"]) == {"text"}, f"value-label layers: {set(vl['layer'])}"



before_copy = len(rows)
rows.extend(dict(r, mode="absolute", view="absolute") for r in dl.to_dict("records"))
assert len(rows) - before_copy == len(dl), f"copied {len(rows) - before_copy} rows; expected {len(dl)}"

assert gm.max() == 20, f"largest median gap is {gm.max()}; expected 20"
RXB_PER_UNIT   = ARC_B_RX_MAX / gm.max()
HALF_B_PER_UNIT = ARC_HALF_MAX / gm.max()

before_arcs_b = len(rows)
for i in range(N_TERMS - 1):
    if i in ZERO_PAIRS:
        continue
    gap_b = gm.iloc[i]
    rx_b = gap_b * RXB_PER_UNIT
    half_b = half_for(rx_b, ROW_H / 2, gap_b * HALF_B_PER_UNIT)
    name_b = PHRASES.index[i]
    for g, spread in enumerate(GLOW_SPREAD):
        arc(f"arc:{name_b}:glow{g}", DOT_X, row_y(i), row_y(i + 1), rx_b,
            half_out=half_b + spread, half_in=half_for(rx_b, ROW_H / 2, half_b + spread),
            steps=24, layer="data", color=HEX[f"glow{g}_{i}"], place=name_b, click=name_b,
            mode="absolute", view="absolute", when="always")
    arc(f"arc:{name_b}:core", DOT_X, row_y(i), row_y(i + 1), rx_b,
    half_b, half_b, 24, "data",
    color=HEX[f"core_{i}"], place=name_b, click=name_b, mode="absolute", view="absolute", when="always")
alb = pd.DataFrame(rows[before_arcs_b:])

cp = pd.DataFrame(rows[before_copy:before_arcs_b])
assert set(cp["mode"]) == {"absolute"}
assert set(cp["view"]) == {"absolute"}
assert (cp.place == cp.click).all()
assert cp.poly_id.str.startswith(("dot:", "text:name_")).all()
expected_names = {PHRASES.index[i] for i in range(N_TERMS - 1) if i not in ZERO_PAIRS}

observed_names = {pid.split(":")[1] for pid in alb.poly_id.unique()}
assert observed_names == expected_names, f"arcs drawn for {sorted(observed_names)}; expected {sorted(expected_names)}"
assert alb.poly_id.nunique() == 44
assert alb.x_px.min() >= DOT_X - 1e-9
assert alb.x_px.max() <= arc_b_right

widest = DOT_X + ARC_B_RX_MAX + half_for(ARC_B_RX_MAX, ROW_H / 2, ARC_HALF_MAX) + max(GLOW_SPREAD)
assert round(alb.x_px.max(), 6) == round(widest, 6), f"widest arc reaches {alb.x_px.max():.2f}; expected {widest:.2f}"
assert (alb.place == alb.click).all(), f"{(alb.place != alb.click).sum()} arc rows have place != click"
assert alb.place.isin(PHRASES.index).all(), "an arc row has a place that is not a phrase"

assert set(alb["mode"]) == {"absolute"}, f"View B arc modes: {set(alb['mode'])}"
assert set(alb["view"]) == {"absolute"}, f"View B arc views: {set(alb['view'])}"
assert set(alb["when"]) == {"always"}, f"View B arc when tags: {set(alb['when'])}"
assert set(alb["layer"]) == {"data"}, f"View B arc layers: {set(alb['layer'])}"


before_band_b = len(rows)
rows.extend(dict(r, mode="absolute", view="absolute") for r in rows[before_band:before_band + len(bn)])
bc = pd.DataFrame(rows[before_band_b:])
assert len(bc) == 4, "expected 4 rows"
assert set(bc["mode"]) == {"absolute"}, f"View bc modes: {set(bc['mode'])}"
assert set(bc["view"]) == {"absolute"}, f"View bc views: {set(bc['view'])}"
assert set(bc["when"]) == {"always"}, f"View bc when: {set(bc['when'])}"
assert set(bc["layer"]) == {"band"}, f"View bc layer: {set(bc['layer'])}"
assert set(pd.DataFrame(rows[before_band:before_band + len(bn)])["mode"]) == {"pairwise"}


TICKS = (0, 25, 50, 75, 100)
GRID_W, TICK_PX = 1, 11
TICK_TOP_BASE = BODY_TOP + TICK_PX * BARLOW.cap + 4
GRID_TOP = TICK_TOP_BASE +  4         # a few px under the label baseline
assert GRID_TOP > TICK_TOP_BASE, "grid starts above the label baseline"
before_grid = len(rows)
for v in TICKS:
    rect(f"grid_{v}", x_pct(v) - GRID_W / 2, GRID_TOP, x_pct(v) + GRID_W / 2, BODY_BOTTOM, "grid",
         color=HEX["grid_line"], mode="absolute", view="absolute", when="always")
    glyph_rows(BARLOW, f"tick_top_{v}", f"{v}%" if v in (0, 100) else f"{v}", x_pct(v), TICK_TOP_BASE,
               TICK_PX, "text", align="center", color=HEX["tick_label"],
               mode="absolute", view="absolute", when="always")
gl = pd.DataFrame(rows[before_grid:])



grid = gl[gl["layer"] == "grid"]
labs = gl[gl["layer"] == "text"]
assert grid.poly_id.nunique() == len(TICKS), f"observed {grid.poly_id.nunique()} gridlines; expected {len(TICKS)}"
assert len(grid) == len(TICKS) * 4, f"gridline rows: observed {len(grid)}"
assert set(gl["layer"]) == {"grid", "text"}, f"gl layers: {set(gl['layer'])}"

for v in TICKS:
    g = grid[grid.poly_id == f"grid_{v}"]
    expected_x = (round(x_pct(v) - GRID_W / 2, 6), round(x_pct(v) + GRID_W / 2, 6))                              # x_pct(v) -/+ half GRID_W
    expected_y = (round(GRID_TOP, 6), round(BODY_BOTTOM, 6))
    observed_x = (round(g.x_px.min(), 6), round(g.x_px.max(), 6))
    observed_y = (round(g.y_px.min(), 6), round(g.y_px.max(), 6))
    assert observed_x == expected_x, f"grid_{v}: x observed {observed_x}; expected {expected_x}"
    assert observed_y == expected_y, f"grid_{v}: y observed {observed_y}; expected {expected_y}"

assert labs.poly_id.str.startswith("text:tick_top_").all(), "gl holds a text row that is not a tick label"
assert labs.y_px.between(BODY_TOP, GRID_TOP).all(), f"tick labels y {labs.y_px.min():.1f}-{labs.y_px.max():.1f}; expected {BODY_TOP}-{GRID_TOP:.1f}"
left_edge  = x_pct(0)   - BARLOW.width("0%",   TICK_PX) / 2 - OVERSHOOT
right_edge = x_pct(100) + BARLOW.width("100%", TICK_PX) / 2 + OVERSHOOT
assert labs.x_px.between(left_edge, right_edge).all(), f"tick labels x {labs.x_px.min():.1f}-{labs.x_px.max():.1f}; expected {left_edge:.1f}-{right_edge:.1f}"
assert right_edge < ZONE_RULE_X0, "the 100% label runs into the zone strip"         # which x is the strip's left edge?
expected_tags = {"mode": {"absolute"}, "view": {"absolute"}, "when": {"always"}}
observed_tags = {c: set(gl[c]) for c in expected_tags}
assert observed_tags == expected_tags, f"gl tags observed {observed_tags}; expected {expected_tags}"

before_zone_b = len(rows)
rows.extend(dict(r, mode="absolute", view="absolute") for r in zt.to_dict("records"))        # same pattern as the dot/name copy
zb = pd.DataFrame(rows[before_zone_b:])

before_sel = len(rows)
for mode in MODES:
    for i, name_s in enumerate(PHRASES.index):
        rect(f"band_sel_{mode}_{name_s}", BAND_X0, row_y(i) - ROW_H / 2, BAND_X1, row_y(i) + ROW_H / 2, "band",
             color=HEX["band_sel"], mode=mode, view=mode, when="selected", place=name_s)
bs = pd.DataFrame(rows[before_sel:])

assert len(bs) == len(PHRASES) * len(MODES) * 4, f"bands: observed {len(bs)} rows; expected {len(PHRASES) * len(MODES) * 4}"
assert bs.groupby("place").poly_id.nunique().eq(len(MODES)).all(), \
    f"bands per phrase: observed {sorted(set(bs.groupby('place').poly_id.nunique()))}; expected {len(MODES)}"
assert set(bs["when"]) == {"selected"} and set(bs["layer"]) == {"band"} and set(bs["click"]) == {"none"}, \
    f"band tags: when {set(bs['when'])}, layer {set(bs['layer'])}, click {set(bs['click'])}"
assert bs["view"].eq(bs["mode"]).all(), "a band's view differs from its mode"
assert bs.y_px.between(BODY_TOP, BODY_BOTTOM).all(), f"bands y runs {bs.y_px.min():.1f} to {bs.y_px.max():.1f}"
for i, name_s in enumerate(PHRASES.index):
    b = bs[bs.place == name_s]
    observed = (round(b.x_px.min(), 6), round(b.x_px.max(), 6), round(b.y_px.min(), 6), round(b.y_px.max(), 6))
    expected = (BAND_X0, BAND_X1, row_y(i) - ROW_H / 2, row_y(i) + ROW_H / 2)       # BAND_X0, BAND_X1, then the row's top and bottom, each rounded to 6
    assert observed == expected, f"{name_s}: band observed {observed}; expected {expected}"

assert len(zb) == len(zt), f"zone copy has {len(zb)} rows; expected {len(zt)}"
assert zb.poly_id.nunique() == zt.poly_id.nunique(), "the copy lost or merged polygons"
assert set(zb["mode"]) == {"absolute"} and set(zb["view"]) == {"absolute"}, f"zone copy tags: {set(zb['mode'])}, {set(zb['view'])}"
assert set(zb["when"]) == {"none"} and set(zb["layer"]) == {"text"}
assert (zb.x_px.values == zt.x_px.values).all() and (zb.y_px.values == zt.y_px.values).all(), "the copy moved"
assert set(pd.DataFrame(rows[before_zone:before_zone + len(zt)])["view"]) == {"pairwise"}, "the original zone rows were retagged"
assert zb.x_px.min() > bb.x_px.max(), f"zone labels start at x = {zb.x_px.min():.1f}; bars/ticks reach {bb.x_px.max():.1f}"


HEAD_PX, HEAD_TRACK, HEAD_GAP = 11, 0.14 * 11, 6       # baseline this far above BODY_TOP
HEAD_BASE = BODY_TOP - HEAD_GAP
before_head = len(rows)
glyph_rows(BARLOW, "head_median", "MEDIAN", AXIS_X0 - LABEL_GAP_R, HEAD_BASE, HEAD_PX, "text", tracking=HEAD_TRACK,
           align="right", color=HEX["col_head"], mode="absolute", view="absolute", when="always")
glyph_rows(BARLOW, "head_middle", "MIDDLE HALF OF ANSWERS", x_pct(50), HEAD_BASE, HEAD_PX, "text", tracking=HEAD_TRACK,
           align="center", color=HEX["col_head"], mode="absolute", view="absolute", when="always")
hh = pd.DataFrame(rows[before_head:])
h_med = hh[hh.poly_id.str.startswith("text:head_median:")]
h_mid = hh[hh.poly_id.str.startswith("text:head_middle:")]
MED_ANCHOR = AXIS_X0 - LABEL_GAP_R

assert len(h_med) > 0 and len(h_mid) > 0, f"header rows: median {len(h_med)}, middle {len(h_mid)}; both must be > 0"
assert len(h_med) + len(h_mid) == len(hh), f"{len(hh) - len(h_med) - len(h_mid)} header rows belong to neither string"

# layer and tags
assert set(hh.layer) == {"text"}, f"header layers {set(hh.layer)}; expected text only"
assert set(hh["mode"]) == {"absolute"} and set(hh.view) == {"absolute"}, "header tags are not absolute"
assert set(hh.when) == {"always"}, f"header when {set(hh.when)}"

# vertical: clear of the button strip above, sitting on HEAD_BASE, above the first row of grid
top_expected = STRIP_BOTTOM + 8
assert hh.y_px.min() >= top_expected, f"cap top observed {hh.y_px.min():.1f}, needs >= {top_expected:.1f}"
assert round(hh.y_px.max(), 6) <= round(HEAD_BASE + OVERSHOOT, 6), f"baseline observed {hh.y_px.max():.1f}, expected <= {HEAD_BASE + OVERSHOOT:.1f}"
HEAD_TICK_GAP = 6
assert labs.y_px.min() - hh.y_px.max() >= HEAD_TICK_GAP, \
    f"header baseline {hh.y_px.max():.1f} is {labs.y_px.min() - hh.y_px.max():.1f} px above the tick labels; expected >= {HEAD_TICK_GAP}"

# horizontal: MEDIAN right-aligned to the value-label column, second string clear of the zone strip
mid_c = (h_mid.x_px.min() + h_mid.x_px.max()) / 2
assert abs(mid_c - x_pct(50)) <= 1, f"MIDDLE HALF is centred on x = {mid_c:.1f}, expected {x_pct(50):.1f}"
assert h_mid.x_px.min() >= AXIS_X0 - OVERSHOOT and h_mid.x_px.max() <= AXIS_X1 + OVERSHOOT, \
    f"MIDDLE HALF runs {h_mid.x_px.min():.1f} to {h_mid.x_px.max():.1f}; the axis is {AXIS_X0} to {AXIS_X1}"
HEAD_SEP = 24

# the two strings must not touch
hbox = lambda d: (d.x_px.min(), d.y_px.min(), d.x_px.max(), d.y_px.max())
assert not boxes_overlap(hbox(h_med), hbox(h_mid), 6), "MEDIAN and MIDDLE HALF collide"
assert not boxes_overlap(hbox(h_med), hbox(h_mid), HEAD_SEP), "the two headers read as one phrase"
assert h_mid.x_px.max() < ZONE_X0, f"MIDDLE HALF right edge {h_mid.x_px.max():.1f} reaches the zone strip"

# ---- Part 4: hero "35 PTS" (View B)
spread = p75 - p25
HB_NAME = spread.idxmax()
assert HB_NAME == "Realistic Possibility", f"widest middle half is {HB_NAME!r}; expected 'Realistic Possibility'"
HB_TEXT = f"{spread.max():.0f} PTS"
assert HB_TEXT == "35 PTS", f"hero reads {HB_TEXT!r}"
assert spread.max() == HEAD["realistic"]["p75"] - HEAD["realistic"]["p25"], "headline and data disagree on the spread"

HB_FIRST, HB_ROWS = names.index("Chances are Slight"), 3
HB_LAST   = HB_FIRST + HB_ROWS - 1
HB_TOP    = row_y(HB_FIRST) - ROW_H / 2 + 8              # a few px of air under the row boundary
HB_GAP_R, HB_PAD_L = 16, 12
HB_GAP_V = HERO_GAP_V
span_names = names[HB_FIRST:HB_LAST + 1]
span_bb    = bb[bb.place.isin(span_names)]
HB_X0 = span_bb.x_px.max() + HB_PAD_L
HB_ROOM = ZONE_X0 - HB_GAP_R - HB_X0
HB_CAPS = ("WIDEST SPREAD", HB_NAME.upper(), f"{p25.loc[HB_NAME]:.0f}% TO {p75.loc[HB_NAME]:.0f}%")                                      # two short lines; one may use f"{p25.loc[HB_NAME]:.0f}% TO {p75.loc[HB_NAME]:.0f}%"
HB_CAP_PX, HB_CAP_TRACK, HB_CAP_LEAD = HERO_CAPTION_PX, HERO_CAP_TRACK, HERO_CAP_LEAD
for ln in HB_CAPS:
    w_ln = BARLOW.width(ln, HB_CAP_PX, HB_CAP_TRACK)
    assert w_ln <= HB_ROOM, f"{ln!r} is {w_ln:.0f} px wide; room is {HB_ROOM:.0f}"
missing = sorted({c for c in HB_TEXT + "".join(HB_CAPS) if ord(c) not in BARLOW.cmap and ord(c) not in TITLE_FONT.cmap})
assert not missing, f"no glyph for {missing}"

HB_PX = min(HERO_PX, math.floor(TITLE_FONT.fit([HB_TEXT], HB_ROOM, HERO_PX)))
HB_W  = TITLE_FONT.width(HB_TEXT, HB_PX)
assert HB_W <= HB_ROOM, f"'{HB_TEXT}' at {HB_PX}px is {HB_W:.0f} px wide; room is {HB_ROOM:.0f}"
assert HB_PX >= 0.5 * HERO_PX, f"View B hero is {HB_PX}px; View A's is {HERO_PX}px, under half"                                    # same size as View A's "2.0"
HB_CAP_H = HB_PX * TITLE_FONT.cap
hb_block = HB_CAP_H + HB_GAP_V + HB_CAP_PX * BARLOW.cap + (len(HB_CAPS) - 1) * HB_CAP_LEAD
hb_cy    = (row_y(HB_FIRST) + row_y(HB_LAST)) / 2       # centred on the seam, as View A does
HB_TOP   = hb_cy - hb_block / 2
assert HB_TOP >= row_y(HB_FIRST) - ROW_H / 2, f"hero block starts {row_y(HB_FIRST) - ROW_H / 2 - HB_TOP:.1f} px above row {HB_FIRST}"
assert HB_TOP + hb_block <= row_y(HB_LAST) + ROW_H / 2, f"block is {hb_block:.0f} px tall; rows {HB_FIRST}-{HB_LAST} allow {row_y(HB_LAST) + ROW_H / 2 - HB_TOP:.0f}"
assert TITLE_FONT.width(HB_TEXT, HB_PX) <= HB_ROOM, "hero number is wider than its room"

hb_num_base = HB_TOP + HB_CAP_H
hb_cap_base = hb_num_base + HB_GAP_V + HB_CAP_PX * BARLOW.cap

# ---- Part 2a: dotted reference line at the About Even median
REF_NAME = "About Even"
REF_ROW  = names.index(REF_NAME)
REF_X    = x_pct(HEAD["about_even"]["median"])
REF_W, REF_ON, REF_OFF = 1.5, 4, 4
n_dash   = int((BODY_BOTTOM - GRID_TOP + REF_OFF) // (REF_ON + REF_OFF))
assert HEAD["about_even"]["median"] == med.iloc[REF_ROW], "headline median and the About Even row disagree"

before_ref = len(rows)
HB_LINE_PAD = 8
gap_y0, gap_y1 = HB_TOP - HB_LINE_PAD, HB_TOP + hb_block + HB_LINE_PAD
dash_ks = [k for k in range(n_dash)
           if GRID_TOP + k * (REF_ON + REF_OFF) + REF_ON < gap_y0 or GRID_TOP + k * (REF_ON + REF_OFF) > gap_y1]
for k in dash_ks:
    y0 = GRID_TOP + k * (REF_ON + REF_OFF)
    rect(f"ref_dash_{k}", REF_X - REF_W / 2, y0, REF_X + REF_W / 2, y0 + REF_ON, "grid",
         color=HEX["ref_line"], mode="absolute", view="absolute", when="always")
rd = pd.DataFrame(rows[before_ref:])

assert rd.poly_id.nunique() == len(dash_ks), f"{rd.poly_id.nunique()} dashes; expected {len(dash_ks)}"
assert len(rd) == 4 * len(dash_ks), f"dash rows: observed {len(rd)}"
assert (round(rd.x_px.min(), 6), round(rd.x_px.max(), 6)) == (round(REF_X - REF_W / 2, 6), round(REF_X + REF_W / 2, 6)), \
    f"dash x observed {rd.x_px.min():.2f} to {rd.x_px.max():.2f}"
assert round(rd.y_px.min(), 6) == round(GRID_TOP, 6), f"first dash starts at {rd.y_px.min():.2f}, expected GRID_TOP"
assert rd.y_px.max() <= BODY_BOTTOM + 1e-9, f"last dash ends at {rd.y_px.max():.2f}, past the body bottom"
assert BODY_BOTTOM - rd.y_px.max() < REF_ON + REF_OFF, "the line stops more than one period short of the bottom"
assert set(rd["layer"]) == {"grid"} and set(rd["mode"]) == {"absolute"} and set(rd["view"]) == {"absolute"} and set(rd["when"]) == {"always"}, "dash tags"
assert round(REF_X, 6) == round(x_pct(50), 6), "the reference line is not on the 50 gridline"
assert n_dash - len(dash_ks) > 0, "no dashes were skipped; the hero has no gap behind it"
assert not ((rd.y_px > gap_y0) & (rd.y_px < gap_y1)).any(), "a dash runs behind the hero"

# ---- Part 2b: its label, on the About Even row
REF_TEXT, REF_PX, REF_GAP = "EVERYONE SAYS 50", 11, 8
REF_TRACK = 0.14 * REF_PX
ref_bar   = bars[bars.poly_id == f"bar:{REF_NAME}"]
REF_TX0   = max(REF_X + REF_GAP, ref_bar.x_px.max() + REF_GAP)      # right of the About Even bar, or REF_GAP right of the reference line, whichever is further right
REF_W_TXT = BARLOW.width(REF_TEXT, REF_PX, REF_TRACK)
REF_LIMIT = ZONE_CX - ZONE_CAP / 2 - 8
assert REF_TX0 + REF_W_TXT <= REF_LIMIT, f"label would end at {REF_TX0 + REF_W_TXT:.1f}; limit {REF_LIMIT:.1f}"

before_reft = len(rows)
glyph_rows(BARLOW, "ref_label", REF_TEXT, REF_TX0, row_y(REF_ROW) + REF_PX * BARLOW.cap / 2, REF_PX, "text",
           tracking=REF_TRACK, color=HEX["ref_text"], mode="absolute", view="absolute", when="none")
rt = pd.DataFrame(rows[before_reft:])

assert len(rt) > 0, "label drew nothing"
assert rt.x_px.min() >= REF_TX0 - OVERSHOOT and rt.x_px.max() <= REF_LIMIT + OVERSHOOT, \
    f"label x runs {rt.x_px.min():.1f} to {rt.x_px.max():.1f}; expected {REF_TX0:.1f} to {REF_LIMIT:.1f}"
cy = row_y(REF_ROW)
assert rt.y_px.between(cy - REF_PX * BARLOW.cap / 2 - OVERSHOOT, cy + REF_PX * BARLOW.cap / 2 + OVERSHOOT).all(), "label is off its row"
rbox = (rt.x_px.min(), rt.y_px.min(), rt.x_px.max(), rt.y_px.max())
tick_b = ticks[ticks.poly_id == f"tick:{REF_NAME}"]
for what, d in (("About Even bar", ref_bar), ("About Even tick", tick_b)):
    assert not boxes_overlap(rbox, (d.x_px.min(), d.y_px.min(), d.x_px.max(), d.y_px.max()), 6), f"label hits the {what}"
assert set(rt["layer"]) == {"text"} and set(rt["mode"]) == {"absolute"} and set(rt["view"]) == {"absolute"} and set(rt["when"]) == {"none"}, "label tags"

# ---- Part 3: outline ring behind the Realistic Possibility bar
OUT_NAME = "Realistic Possibility"
OUT_ROW  = names.index(OUT_NAME)
OUTLINE_PAD = 2
out_bar  = bars[bars.poly_id == f"bar:{OUT_NAME}"]
ox0, ox1 = out_bar.x_px.min() - OUTLINE_PAD, out_bar.x_px.max() + OUTLINE_PAD
OUT_H    = BAR_H + 2 * OUTLINE_PAD

before_out = len(rows)
pill(f"bar_outline:{OUT_NAME}", ox0, ox1, row_y(OUT_ROW), OUT_H, "data",
     color=HEX["bar_outline"], place=OUT_NAME, click=OUT_NAME, mode="absolute", view="absolute", when="always")
ol = pd.DataFrame(rows[before_out:])

assert len(ol) == 18, f"outline has {len(ol)} rows; expected {2 * (8 + 1)}"
assert (round(ol.x_px.min(), 6), round(ol.x_px.max(), 6)) == (round(ox0, 6), round(ox1, 6)), \
    f"outline x observed {ol.x_px.min():.2f} to {ol.x_px.max():.2f}; expected {ox0:.2f} to {ox1:.2f}"
assert (round(ol.y_px.min(), 6), round(ol.y_px.max(), 6)) == (round(row_y(OUT_ROW) - OUT_H / 2, 6), round(row_y(OUT_ROW) + OUT_H / 2, 6)), \
    f"outline y observed {ol.y_px.min():.2f} to {ol.y_px.max():.2f}"
assert ol.x_px.min() >= AXIS_X0 - 1e-9 and ol.x_px.max() <= AXIS_X1 + 1e-9, "the outline leaves the axis"
assert ol.y_px.min() > row_y(OUT_ROW) - ROW_H / 2 and ol.y_px.max() < row_y(OUT_ROW) + ROW_H / 2, "the outline spills into a neighbouring row"
assert round(ol.x_px.min(), 6) < round(out_bar.x_px.min(), 6) and round(ol.x_px.max(), 6) > round(out_bar.x_px.max(), 6), "the outline does not enclose the bar"
assert (ol.place == OUT_NAME).all() and (ol.click == OUT_NAME).all(), "outline place/click"
assert set(ol["layer"]) == {"data"} and set(ol["mode"]) == {"absolute"} and set(ol["view"]) == {"absolute"} and set(ol["when"]) == {"always"}, "outline tags"



before_hb = len(rows)
glyph_rows(TITLE_FONT, "hero_b_num", HB_TEXT, HB_X0, hb_num_base, HB_PX, "text",
           color=HEX["hero_num"], mode="absolute", view="absolute", when="none")
for j, ln in enumerate(HB_CAPS):
    glyph_rows(BARLOW, f"hero_b_cap_{j}", ln, HB_X0, hb_cap_base + j * HB_CAP_LEAD, HB_CAP_PX, "text",
               tracking=HB_CAP_TRACK, color=HEX["hero_cap"], mode="absolute", view="absolute", when="none")
hb = pd.DataFrame(rows[before_hb:])

hb_box = (hb.x_px.min(), hb.y_px.min(), hb.x_px.max(), hb.y_px.max())
assert hb.x_px.min() >= HB_X0 - OVERSHOOT and hb.x_px.max() <= ZONE_X0 - HB_GAP_R + OVERSHOOT, f"hero x runs {hb.x_px.min():.1f} to {hb.x_px.max():.1f}"
hb_lo, hb_hi = HB_TOP - Y_SLACK, HB_TOP + hb_block + Y_SLACK
assert hb.y_px.min() >= hb_lo and hb.y_px.max() <= hb_hi, \
    f"hero y observed {hb.y_px.min():.1f} to {hb.y_px.max():.1f}; expected {hb_lo:.1f} to {hb_hi:.1f}"

near = bb[(bb.y_px >= hb_box[1] - 8) & (bb.y_px <= hb_box[3] + 8)]
assert near.x_px.max() + 8 < hb_box[0], f"a bar or tick at x = {near.x_px.max():.1f} is within 8 px of the hero at {hb_box[0]:.1f}"
assert zb.x_px.min() - 8 > hb_box[2], f"zone labels at x = {zb.x_px.min():.1f} are within 8 px of the hero's right edge {hb_box[2]:.1f}"

assert set(hb["layer"]) == {"text"} and set(hb["mode"]) == {"absolute"} and set(hb["view"]) == {"absolute"} and set(hb["when"]) == {"none"}, "hero tags"
assert (hb.place == "none").all() and (hb.click == "none").all(), "hero place/click"

# ---- 4c  card frame (centred modal)
CARD_W, CARD_SHADOW, CARD_LINE = 300, 4, 2
CARD_PAD_X, CARD_PAD_TOP, CARD_PAD_BOT = 18, 12, 14
CLOSE_H, DIVIDER_GAP = 44, 12
LABEL_PX, VALUE_PX = 15, 15
LINE_H = 1.35 * VALUE_PX

# offsets from the card's top edge; later steps add CARD_TOP to these
rel_hit_y1    = CARD_LINE + CARD_PAD_TOP + CLOSE_H
rel_big_base  = rel_hit_y1 + ROW_GAP + BIG_PX * BARLOW.cap
rel_small_base = rel_big_base + ROW_GAP + SMALL_PX * BARLOW.cap                         # big_base + ROW_GAP + SMALL_PX * cap
rel_div_y     = rel_small_base + DIVIDER_GAP                         # small_base + DIVIDER_GAP

LABEL_VALUE_GAP = LINE_H - VALUE_PX * BARLOW.cap
GROUP_GAP       = 10 + LINE_H - LABEL_PX * BARLOW.cap
LABEL_TOP_GAP   = 12 + (LINE_H - LABEL_PX * BARLOW.cap) / 2
rel_value_base, rel_label_base, prev = [], [], rel_div_y + 1
for g in range(3):                           # three label/value groups
    lb = prev + (LABEL_TOP_GAP if g == 0 else GROUP_GAP) + LABEL_PX * BARLOW.cap
    vb = lb + LABEL_VALUE_GAP + VALUE_PX * BARLOW.cap
    rel_label_base.append(lb)
    rel_value_base.append(vb); prev = vb

CARD_H   = rel_value_base[-1] + CARD_PAD_BOT + CARD_LINE                              # last value baseline + CARD_PAD_BOT + CARD_LINE
assert CARD_H < BODY_H, f"card is {CARD_H:.0f} px tall; the body is {BODY_H} px"
CARD_X0  = (W - CARD_W) / 2
CARD_TOP = BODY_TOP + (BODY_H - CARD_H) / 2                              # centred in the body: BODY_TOP + (body height - CARD_H) / 2
CARD_RIGHT, CARD_BOTTOM = CARD_X0 + CARD_W, CARD_TOP + CARD_H

before_card = len(rows)
for mode in MODES:
    rect(f"card_shadow_{mode}", CARD_X0, CARD_TOP + CARD_SHADOW, CARD_RIGHT, CARD_BOTTOM + CARD_SHADOW,
     "cardframe", color=HEX["card_shadow"], mode=mode, view=mode, when="selected")
    rect(f"card_border_{mode}", CARD_X0, CARD_TOP, CARD_RIGHT, CARD_BOTTOM, "cardframe", color=HEX["card_border"], mode=mode, view=mode, when="selected")
    rect(f"card_body_{mode}", CARD_X0 + CARD_LINE, CARD_TOP + CARD_LINE, CARD_RIGHT - CARD_LINE, CARD_BOTTOM - CARD_LINE, "cardframe", color=HEX["card_body"], mode=mode, view=mode, when="selected")
cf = pd.DataFrame(rows[before_card:])

assert len(cf) == len(MODES) * 12, f"card frame rows: observed {len(cf)}; expected {len(MODES) * 12}"
assert CARD_X0 == W - CARD_RIGHT, f"card frame is not centred: {CARD_X0:.1f} != {W - CARD_RIGHT:.1f}"
assert round(CARD_TOP - BODY_TOP, 6) == round(BODY_BOTTOM - CARD_BOTTOM, 6), f"card frame is not vertically centred: {CARD_TOP - BODY_TOP:.1f} != {BODY_BOTTOM - CARD_BOTTOM:.1f}"
assert CARD_RIGHT + CARD_SHADOW <= W, f"card frame right edge {CARD_RIGHT + CARD_SHADOW:.1f} exceeds canvas width {W}"
assert CARD_BOTTOM + CARD_SHADOW <= foot_base1 - FOOT_PX * BARLOW.cap, f"card frame bottom edge {CARD_BOTTOM + CARD_SHADOW:.1f} is below the footer text top {foot_base1 - FOOT_PX * BARLOW.cap:.1f}"
assert set(cf["layer"]) == {"cardframe"}, f"card frame layers: {set(cf['layer'])}"
assert set(cf["when"]) == {"selected"}, f"card frame when: {set(cf['when'])}"
assert set(cf["place"]) == {"none"} and set(cf["click"]) == {"none"}, f"card frame place/click: {set(cf['place'])}, {set(cf['click'])}"
assert (cf["mode"] == cf["view"]).all(), f"card frame mode/view: {cf['mode'].unique()}, {cf['view'].unique()}"
assert set(cf["mode"]) == set(MODES), f"card frame modes: {set(cf['mode'])}"
for mode in MODES:
    X, Y = "x_px", "y_px"
    for shape, (x0, y0, x1, y1) in {
        "card_shadow": (CARD_X0, CARD_TOP + CARD_SHADOW, CARD_RIGHT, CARD_BOTTOM + CARD_SHADOW),
        "card_border": (CARD_X0, CARD_TOP, CARD_RIGHT, CARD_BOTTOM),
        "card_body":   (CARD_X0 + CARD_LINE, CARD_TOP + CARD_LINE, CARD_RIGHT - CARD_LINE, CARD_BOTTOM - CARD_LINE),
    }.items():
        g = cf[cf["poly_id"] == f"{shape}_{mode}"]
        observed = (round(g[X].min(), 6), round(g[Y].min(), 6), round(g[X].max(), 6), round(g[Y].max(), 6))
        expected = tuple(round(v, 6) for v in (x0, y0, x1, y1))
        assert observed == expected, f"{shape} {mode}: observed {observed}; expected {expected}"
# body is inside border, check body is inside border, and border is inside shadow
assert CARD_X0 < CARD_X0 + CARD_LINE < CARD_RIGHT - CARD_LINE < CARD_RIGHT, f"card frame coordinates: {CARD_X0}, {CARD_X0 + CARD_LINE}, {CARD_RIGHT - CARD_LINE}, {CARD_RIGHT}"
assert CARD_TOP < CARD_TOP + CARD_LINE < CARD_BOTTOM - CARD_LINE < CARD_BOTTOM, f"card frame coordinates: {CARD_TOP}, {CARD_TOP + CARD_LINE}, {CARD_BOTTOM - CARD_LINE}, {CARD_BOTTOM}"

# ---- 4d  close button
CLOSE, CLOSE_PX, CLOSE_PAD = "Close ×", 16, 8
missing = sorted({c for c in CLOSE if ord(c) not in BARLOW.cmap})
assert not missing, f"BARLOW has no glyph for {missing} in CLOSE"
close_w = BARLOW.width(CLOSE, CLOSE_PX)

hit_x1 = CARD_RIGHT - CARD_LINE - CARD_PAD_X  # card right edge, minus the border, minus the side padding
hit_x0 = hit_x1 - close_w -  2 * CLOSE_PAD        # hit_x1 minus the text width, minus padding on both sides
hit_y0 = CARD_TOP + CARD_LINE + CARD_PAD_TOP  # card top, plus the border, plus CARD_PAD_TOP
hit_y1 = hit_y0 + CLOSE_H                     # hit_y0 plus CLOSE_H
close_base = hit_y0 + CLOSE_H / 2 + CLOSE_PX * BARLOW.cap / 2            # hit centre, plus half the cap height of CLOSE_PX

before_close = len(rows)
for mode in MODES:
    rect(f"card_hit_{mode}", hit_x0, hit_y0, hit_x1, hit_y1, "closebtn",
         color=HEX["card_hit"], mode=mode, view=mode, when="selected", place="none", click="close")
    glyph_rows(BARLOW, f"card_close_{mode}", CLOSE, hit_x1 - CLOSE_PAD, close_base, CLOSE_PX, "closebtn",
               align="right", color=HEX["card_close"], mode=mode, view=mode, when="selected", place="none", click="close")
cb = pd.DataFrame(rows[before_close:])
assert round(hit_y1, 6) == round(CARD_TOP + rel_hit_y1, 6), f"close button bottom {hit_y1:.1f} != {CARD_TOP + rel_hit_y1:.1f}"
assert set(cb["layer"]) == {"closebtn"}, f"close button layers: {set(cb['layer'])}"
assert set(cb["when"]) == {"selected"}, f"close button when: {set(cb['when'])}"
assert set(cb["place"]) == {"none"}, f"close button place: {set(cb['place'])}"
assert set(cb["click"]) == {"close"}, f"close button click: {set(cb['click'])}"
assert (cb["view"] == cb["mode"]).all(), f"close button mode/view: {cb['mode'].unique()}, {cb['view'].unique()}"
assert set(cb["mode"]) == set(MODES), f"close button modes: {set(cb['mode'])}"
for mode in MODES:
    g = cb[cb["poly_id"] == f"card_hit_{mode}"]
    observed = (round(g["x_px"].min(), 6), round(g["y_px"].min(), 6), round(g["x_px"].max(), 6), round(g["y_px"].max(), 6))
    expected = tuple(round(v, 6) for v in (hit_x0, hit_y0, hit_x1, hit_y1))
    assert observed == expected, f"card_hit {mode}: observed {observed}; expected {expected}"
    assert len(g) == 4, f"card_hit {mode}: observed {len(g)} rows; expected 4"
assert hit_x0 > CARD_X0 + CARD_LINE, f"close button left {hit_x0:.1f} is not inside the card body {CARD_X0 + CARD_LINE:.1f}"
assert hit_y1 < CARD_BOTTOM - CARD_LINE, f"close button bottom {hit_y1:.1f} is not inside the card body {CARD_BOTTOM - CARD_LINE:.1f}"
ct = cb[cb.poly_id.str.startswith("closebtn:card_close_")]
assert len(ct) > 0, "close text drew nothing"
assert ct.x_px.between(hit_x0 - OVERSHOOT, hit_x1 + OVERSHOOT).all(), f"close text x runs {ct.x_px.min():.2f} to {ct.x_px.max():.2f}; hit runs {hit_x0:.2f} to {hit_x1:.2f}"
assert ct.y_px.between(hit_y0 - OVERSHOOT, hit_y1 + OVERSHOOT).all(), f"close text y runs {ct.y_px.min():.2f} to {ct.y_px.max():.2f}; hit runs {hit_y0:.2f} to {hit_y1:.2f}"
observed_w = ct.x_px.max() - ct.x_px.min()
BEARING = 2      # px; ink sits inside the advance width by up to one side bearing at each end
assert close_w - BEARING <= observed_w <= close_w + OVERSHOOT, \
    f"close text is {observed_w:.2f} px wide; advance width is {close_w:.2f}"
anchor = hit_x1 - CLOSE_PAD
assert anchor - BEARING <= ct.x_px.max() <= anchor + OVERSHOOT, \
    f"close text right edge {ct.x_px.max():.2f}; anchor {anchor:.2f}"
    
# ---- 4e  card header: divider, then name / big median / small line per phrase
CARD_TEXT_X = CARD_X0 + CARD_PAD_X + CARD_LINE
name_base   = (hit_y0 + hit_y1) / 2 + NAME_PX * BARLOW.cap / 2
big_base    = CARD_TOP + rel_big_base
small_base  = CARD_TOP + rel_small_base
div_y       = CARD_TOP + rel_div_y

SMALL_TEXT = NOTES["absolute"]
assert BARLOW.width(SMALL_TEXT, SMALL_PX) <= hit_x1 - CARD_TEXT_X, f"small line is {BARLOW.width(SMALL_TEXT, SMALL_PX):.0f} px wide; room is {hit_x1 - CARD_TEXT_X:.0f}"

before_head_c = len(rows)
for mode in MODES:
    rect(f"card_divider_{mode}", CARD_TEXT_X, div_y, hit_x1, div_y + 1, "cardframe",
         color=HEX["card_divider"], mode=mode, view=mode, when="selected", place="none")
    for i, ph in enumerate(PHRASES.index):
        big = f"{med.iloc[i]:.0f}%"
        glyph_rows(NAME_FONT,  f"card_name_{mode}_{ph}",  ph,         CARD_TEXT_X, name_base,  NAME_PX,  "cardname",
                    color=HEX["card_name"],  mode=mode, view=mode, when="selected", place=ph)
        glyph_rows(BIG_FONT,   f"card_big_{mode}_{ph}",   big,        CARD_TEXT_X, big_base,   BIG_PX,   "cardname",
                    color=HEX["card_big"],   mode=mode, view=mode, when="selected", place=ph)
        glyph_rows(SMALL_FONT, f"card_small_{mode}_{ph}", SMALL_TEXT, CARD_TEXT_X, small_base, SMALL_PX, "cardname",
                    color=HEX["card_small"], mode=mode, view=mode, when="selected", place=ph)
hc = pd.DataFrame(rows[before_head_c:])

dv = hc[hc["layer"] == "cardframe"]
tx = hc[hc["layer"] == "cardname"]

# baselines, derived a second way from absolute values
assert round(big_base, 6)   == round(hit_y1 + ROW_GAP + BIG_PX * BARLOW.cap, 6), f"big_base is {big_base:.6f}; expected {hit_y1 + ROW_GAP + BIG_PX * BARLOW.cap:.6f}"
assert round(small_base, 6) == round(big_base + ROW_GAP + SMALL_PX * BARLOW.cap, 6), f"small_base is {small_base:.6f}; expected {big_base + ROW_GAP + SMALL_PX * BARLOW.cap:.6f}"
assert round(div_y, 6)      == round(small_base + DIVIDER_GAP, 6), f"div_y is {div_y:.6f}; expected {small_base + DIVIDER_GAP:.6f}"

# divider
assert len(dv) == len(MODES) * 4, f"Expected 4 rows for each mode, got {len(dv)}"                              # 4 rows per mode
for mode in MODES:
    g = dv[dv["poly_id"] == f"card_divider_{mode}"]
    assert len(g) == 4, f"card_divider {mode}: observed {len(g)} rows; expected 4"
    observed = (round(g["x_px"].min(), 6), round(g["y_px"].min(), 6), round(g["x_px"].max(), 6), round(g["y_px"].max(), 6))
    expected = tuple(round(v, 6) for v in (CARD_TEXT_X, div_y, hit_x1, div_y + 1))
    assert observed == expected, f"card_divider {mode}: observed {observed}; expected {expected}"

# coverage: each of the three strings, every phrase, every mode
for stem in ("card_name_", "card_big_", "card_small_"):
    for mode in MODES:
        s = tx[tx["poly_id"].str.contains(f"{stem}{mode}_")]
        assert s["place"].nunique() == N_TERMS, f"Expected {N_TERMS} unique places for {stem}{mode}_, got {s['place'].nunique()}"

# text zone
assert tx.y_px.between(hit_y0 - OVERSHOOT, div_y).all(), f"card text y_px is out of bounds: {tx[~tx.y_px.between(hit_y0 - OVERSHOOT, div_y)].shape[0]} rows"
assert tx.x_px.between(CARD_TEXT_X - OVERSHOOT, hit_x1 + OVERSHOOT).all(), f"card text x_px is out of bounds: {tx[~tx.x_px.between(CARD_TEXT_X - OVERSHOOT, hit_x1 + OVERSHOOT)].shape[0]} rows"

# the longest name clears the Close button
NAME_CLEAR = 8
widest_name = max(NAME_FONT.width(p, NAME_PX) for p in PHRASES.index)
assert CARD_TEXT_X + widest_name + NAME_CLEAR <= hit_x0, f"widest name is {CARD_TEXT_X + widest_name:.1f}; Close button left edge is {hit_x0:.1f}"

# tags
assert set(tx["when"]) == {"selected"} and set(tx["click"]) == {"none"}, f"card text when/click: {set(tx['when'])}, {set(tx['click'])}"
assert tx["place"].isin(PHRASES.index).all(), f"card text place: {tx['place'].unique()}"
assert set(dv["place"]) == {"none"} and set(dv["when"]) == {"selected"}, f"card divider place/when: {set(dv['place'])}, {set(dv['when'])}"
assert (hc["view"] == hc["mode"]).all(), f"view/mode mismatch: {hc[hc['view'] != hc['mode']].shape[0]} rows"
assert set(hc["layer"]) == {"cardframe", "cardname"}, f"card layers: {set(hc['layer'])}"




# ---- 4f  card body: three label/value groups
assert PHRASES["win_rate"].between(0, 1).all(), f"win_rate runs {PHRASES['win_rate'].min()} to {PHRASES['win_rate'].max()}; expected 0 to 1"
label_base = [CARD_TOP + r for r in rel_label_base]
value_base = [CARD_TOP + r for r in rel_value_base]

CARD_LABELS = ("MIDDLE HALF OF ANSWERS", "HEAD-TO-HEAD", "NEXT PHRASE DOWN")
LABEL_TRACK = .14 * LABEL_PX                       # 0.14em at LABEL_PX, in px
INNER_W     = hit_x1 - CARD_TEXT_X

def card_values(i):
    ph = PHRASES.index[i]
    if p25.iloc[i] == p75.iloc[i]:
        v1 = f"Everyone's middle half said {p25.iloc[i]:.0f}%"
    else:
        v1 = f"{p25.iloc[i]:.0f}% to {p75.iloc[i]:.0f}% ({p75.iloc[i] - p25.iloc[i]:.0f} points wide)"
    v2 = f"Rank {PHRASES['rank_pair'].iloc[i]} of {N_TERMS}, wins {PHRASES['win_rate'].iloc[i]:.0%} of matchups"
    if i == N_TERMS - 1:
        v3 = "Last on the ladder"
    elif gm.iloc[i] == 0:
        v3 = f"Same median as {PHRASES.index[i + 1]}"
    else:
        v3 = f"{PHRASES.index[i + 1]} is {gm.iloc[i]:.0f} points lower"
    return v1, v2, v3
n_flat = int((p25 == p75).sum())
assert sum(card_values(i)[0].startswith("Everyone") for i in range(N_TERMS)) == n_flat, f"expected {n_flat} flat ranges; observed {sum(card_values(i)[0].startswith('Everyone') for i in range(N_TERMS))}"
# widths first, before drawing
for i in range(N_TERMS):
    for v in card_values(i):
        assert BARLOW.width(v, VALUE_PX) <= INNER_W, f"value '{v}' is {BARLOW.width(v, VALUE_PX):.1f} px wide; room is {INNER_W:.1f}"
for t in CARD_LABELS:
    assert BARLOW.width(t, LABEL_PX, LABEL_TRACK) <= INNER_W, f"label '{t}' is {BARLOW.width(t, LABEL_PX, LABEL_TRACK):.1f} px wide; room is {INNER_W:.1f}"
assert not any("nan" in v.lower() for i in range(N_TERMS) for v in card_values(i)), "a card string contains nan"
before_body = len(rows)
for mode in MODES:
    for g, text in enumerate(CARD_LABELS):
        glyph_rows(BARLOW, f"card_label_{mode}_{g}", text, CARD_TEXT_X, label_base[g], LABEL_PX, "cardframe",
                   tracking=LABEL_TRACK, color=HEX["card_label"], mode=mode, view=mode, when="selected", place="none")
    for i, ph in enumerate(PHRASES.index):
        for g, v in enumerate(card_values(i)):
            glyph_rows(BARLOW, f"card_value_{mode}_{ph}_{g}", v, CARD_TEXT_X, value_base[g], VALUE_PX, "cardname",
                    color=HEX["card_value"], mode=mode, view=mode, when="selected", place=ph)
bd = pd.DataFrame(rows[before_body:])


# baselines, derived a second way from absolute values
assert round(label_base[0], 6) == round(div_y + 1 + LABEL_TOP_GAP + LABEL_PX * BARLOW.cap, 6), f"label_base[0] is {label_base[0]:.6f}; expected {div_y + 1 + LABEL_TOP_GAP + LABEL_PX * BARLOW.cap:.6f}"
for g in range(3):
    assert round(value_base[g], 6) == round(label_base[g] + LABEL_VALUE_GAP + VALUE_PX * BARLOW.cap, 6), f"value_base[{g}] is {value_base[g]:.6f}; expected {label_base[g] + LABEL_VALUE_GAP + VALUE_PX * BARLOW.cap:.6f}"
    if g > 0:
        assert round(label_base[g], 6) == round(value_base[g - 1] + GROUP_GAP + LABEL_PX * BARLOW.cap, 6), f"label_base[{g}] is {label_base[g]:.6f}; expected {value_base[g - 1] + GROUP_GAP + LABEL_PX * BARLOW.cap:.6f}"

# coverage: each of the three strings, every phrase, every mode
for mode in MODES:
    for g in range(3):
        vals = bd[bd["poly_id"].str.startswith(tuple(f"cardname:card_value_{mode}_{ph}_{g}:" for ph in PHRASES.index))]
        assert vals["place"].nunique() == N_TERMS, f"value {g} {mode}: observed {vals['place'].nunique()} phrases; expected {N_TERMS}"
    labs = bd[bd["poly_id"].str.startswith(f"cardframe:card_label_{mode}_")]
    assert labs["poly_id"].str.extract(rf"card_label_{mode}_(\d)")[0].nunique() == 3, f"{mode}: expected 3 labels"

# text zone, 4f
assert bd.y_px.between(div_y, CARD_BOTTOM - CARD_LINE).all(), \
    f"card body y runs {bd.y_px.min():.1f} to {bd.y_px.max():.1f}; expected {div_y:.1f} to {CARD_BOTTOM - CARD_LINE:.1f}"
assert bd.x_px.between(CARD_TEXT_X - OVERSHOOT, hit_x1 + OVERSHOOT).all(), \
    f"card body x runs {bd.x_px.min():.1f} to {bd.x_px.max():.1f}; expected {CARD_TEXT_X - OVERSHOOT:.1f} to {hit_x1 + OVERSHOOT:.1f}"

# tags
assert set(bd["when"]) == {"selected"} and set(bd["click"]) == {"none"}, f"card text when/click: {set(bd['when'])}, {set(bd['click'])}"
vals = bd[bd["layer"] == "cardname"]
labs = bd[bd["layer"] == "cardframe"]
assert vals["place"].isin(PHRASES.index).all(), f"card value places: {vals['place'].unique()}"
assert set(labs["place"]) == {"none"}, f"card label places: {set(labs['place'])}"
assert (bd["view"] == bd["mode"]).all(), f"view/mode mismatch: {bd[bd['view'] != bd['mode']].shape[0]} rows"
assert set(bd["layer"]) == {"cardframe", "cardname"}, f"card layers: {set(bd['layer'])}"
n_same = sum(card_values(i)[2].startswith("Same median") for i in range(N_TERMS))
assert n_same == len(ZERO_PAIRS), f"{n_same} 'Same median' lines; expected {len(ZERO_PAIRS)}"
label_left = AXIS_X0 - LABEL_GAP_R - BARLOW.width("50%", LABEL_B_PX)
assert CARD_RIGHT <= label_left, f"card edge {CARD_RIGHT:.1f} reaches the median labels at {label_left:.1f}"

card_all = pd.DataFrame(rows[before_card:])
assert len(card_all) == len(cf) + len(cb) + len(hc) + len(bd), f"card_all has {len(card_all)} rows; expected {len(cf) + len(cb) + len(hc) + len(bd)}"
inner = pd.concat([cb, hc, bd])   # contents only: no shadow, border or body
inner_left = CARD_X0 + CARD_LINE
assert inner["x_px"].min() >= inner_left, f"content reaches x {inner['x_px'].min():.1f}; inner edge is {inner_left:.1f}"
inner_right = CARD_RIGHT - CARD_LINE
assert inner["x_px"].max() <= inner_right, f"content reaches x {inner['x_px'].max():.1f}; inner edge is {inner_right:.1f}"
inner_top = CARD_TOP + CARD_LINE
assert inner["y_px"].min() >= inner_top, f"content reaches y {inner['y_px'].min():.1f}; inner edge is {inner_top:.1f}"
inner_bottom = CARD_BOTTOM - CARD_LINE
assert inner["y_px"].max() <= inner_bottom, f"content reaches y {inner['y_px'].max():.1f}; inner edge is {inner_bottom:.1f}"
# 1  six text items per phrase and mode
phr = card_all[card_all["place"].isin(PHRASES.index)].copy()
phr["key"] = phr["poly_id"].str.split(":").str[1]            # the middle piece of layer:key:rid
items_per = phr.groupby(["mode", "place"])["key"].nunique()
expected_items = 3 + len(CARD_LABELS)
assert len(items_per) == len(MODES) * N_TERMS, \
    f"phrase/mode groups: observed {len(items_per)}; expected {len(MODES) * N_TERMS}"
assert (items_per == expected_items).all(), \
    f"item counts differ from {expected_items}: {items_per[items_per != expected_items]}"


# 2  colour set per phrase and mode
expected_colors = {
    HEX[k] for k in ("card_name", "card_big", "card_small", "card_value")
}
colors_per = phr.groupby(["mode", "place"])["color"].apply(set)
wrong_colors = colors_per[~colors_per.apply(lambda colors: colors == expected_colors)]
assert wrong_colors.empty, f"unexpected card colors: {wrong_colors}"

# 3  shared items per mode
shared = card_all[card_all["place"] == "none"]
for mode in MODES:
    s = shared[shared["mode"] == mode]
    rect_n = s.loc[~s["poly_id"].str.contains(":"), "poly_id"].nunique()
    text_n = s.loc[s["poly_id"].str.contains(":"), "poly_id"].str.split(":").str[1].nunique()
    assert rect_n == 5, f"{mode}: observed {rect_n} rects; expected 5"
    assert text_n == 4, f"{mode}: observed {text_n} text items; expected 4"

cv = pd.DataFrame(rows)
used    = set(cv["color"])
stacked = {hex_ for _, hex_ in STACK}
assert used <= stacked, f"drawn but not in STACK: {sorted(used - stacked)}"
unused = [name for name, hex_ in STACK if hex_ not in used]
assert not unused, f"in STACK but never drawn: {unused}"

GUIDES = {                          # name -> ("x" or "y", value); add a line per new constant
    "BODY_TOP":    ("y", BODY_TOP),
    "GRID_TOP":    ("y", GRID_TOP),
    "STRIP_BOTTOM": ("y", STRIP_BOTTOM),
    "AXIS_X0":     ("x", AXIS_X0),
    "AXIS_X1":     ("x", AXIS_X1),
    "ZONE_X0":     ("x", ZONE_X0),
    "ZONE_RULE_X0": ("x", ZONE_RULE_X0),
    "REF_X":        ("x", REF_X),
    "REF_TX0":      ("x", REF_TX0),
    "OUT_X0":       ("x", ox0),
    "HB_X0":        ("x", HB_X0),
    "HB_TOP":       ("y", HB_TOP)
}

GUIDE_LABEL_Y0 = 12




def preview(view, path, guides=None, selected=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    df = pd.DataFrame(rows)
    df = df[df["view"] == view].copy()
    if selected is None:
        df = df[df["when"] != "selected"]
    else:
        df = df[(df["when"] != "selected") | df["place"].isin([selected, "none"])]
    z_by_color = z_table.groupby("color")["z"].max()
    df["z"] = df["color"].map(z_by_color)
    assert df["z"].notna().all(), f"colors with no level: {sorted(df[df['z'].isna()]['color'].unique())}"
    df = df.sort_values("z", ascending=False, kind="stable")      # which end of Z is the back?
    

    fig = plt.figure(figsize=(W / 100, H_PX / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor("#" + PAGE)
    ax.set_xlim(0, W); ax.set_ylim(H_PX, 0); ax.axis("off")    # y grows downward in our pixels
    for pid, g in df.groupby("poly_id", sort=False):
        ax.fill(g["x_px"], g["y_px"], color="#" + g["color"].iloc[0], linewidth=0)
    if guides:
        for k, (name, (axis, v)) in enumerate(guides.items()):
            if axis == "y":
                ax.axhline(v, color="#00FFAA", linewidth=0.6)
                ax.text(4, v - 2, f"{name} {v:.1f}", color="#00FFAA", fontsize=6)
            else:
                ax.axvline(v, color="#00FFAA", linewidth=0.6)
                right_side = v > W - 80
                ax.text(v - 2 if right_side else v + 2, GUIDE_LABEL_Y0 + 9 * (k % 6),
            f"{name} {v:.1f}", color="#00FFAA", fontsize=6, ha="right" if right_side else "left")
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)

preview("pairwise", HERE / "preview_pairwise.png")
preview("absolute", HERE / "preview_absolute.png")
preview("absolute", HERE / "guides_absolute.png", guides=GUIDES)
preview("pairwise", HERE / "preview_selected.png", selected="About Even")
preview("absolute", HERE / "preview_card.png", selected="About Even")
preview("pairwise", HERE / "preview_card_last.png", selected="Almost No Chance")   # last phrase
preview("absolute", HERE / "preview_card_same.png", selected="Likely")             # "Same median as Probable"


# 5  ASSERTS: before the conversion
canvas = pd.DataFrame(rows)                              # first line: the only build
rows_at_build = len(rows)
assert not canvas.duplicated(subset=["mode", "poly_id", "point_order"]).any(), f"duplicate vertices: {canvas[canvas.duplicated(subset=['mode', 'poly_id', 'point_order'], keep=False)].shape[0]} rows"

CONTRACT = ["mode", "view", "when", "place", "click"]
missing = canvas[CONTRACT].isna().sum()
assert missing.sum() == 0, f"missing values in columns: {missing[missing > 0].index.tolist()}"

VOCAB = {
    "mode":  set(MODES),
    "view":  set(MODES),
    "when":  {"always", "none", "selected"},
    "layer": set(LAYERS),
}
for col, allowed in VOCAB.items():
    bad = set(canvas[col]) - allowed
    assert not bad, f"{col}: unexpected values {sorted(bad)}"

phrases = set(PHRASES.index)
PLACE_OK = phrases | {"none"}
CLICK_OK = phrases | {"none", "close"} | set(MODES)
assert set(canvas["place"]) <= PLACE_OK, f"unexpected values in 'place': {set(canvas['place']) - PLACE_OK}"
assert set(canvas["click"]) <= CLICK_OK, f"unexpected values in 'click': {set(canvas['click']) - CLICK_OK}"

sel = canvas[(canvas["when"] == "selected") & (canvas["place"] != "none")]
for mode in MODES:
    have = set(sel.loc[sel["mode"] == mode, "place"])
    gap = phrases - have
    assert not gap, f"{mode}: clicking these phrases shows nothing: {sorted(gap)}"

# 5  bounds: Section 6's lon/lat range depends on these
assert canvas["x_px"].between(0, W).all(), f"x runs {canvas['x_px'].min():.1f} to {canvas['x_px'].max():.1f}; expected 0 to {W}"
assert canvas["y_px"].between(0, H_PX).all(), f"y runs {canvas['y_px'].min():.1f} to {canvas['y_px'].max():.1f}; expected 0 to {H_PX}"


# 6  row budget
ROW_BUDGET = 190_000   # 185,493 rows, 0.94 s median click (n=20) measured at 184,591 rows, Tableau Public, 2026-12-02
assert len(canvas) < ROW_BUDGET, f"{len(canvas)} rows; the budget is {ROW_BUDGET:,}"

# 7  no degenerate shapes: your existing `sizes` check
sizes = canvas.groupby(["layer", "poly_id"]).agg(w=("x_px", lambda s: s.max() - s.min()), h=("y_px", lambda s: s.max() - s.min()))
bad_shapes = sizes[(sizes.w <= 0) | (sizes.h <= 0)]
assert bad_shapes.empty, f"degenerate shapes: {bad_shapes.index.tolist()}"

assert canvas[["mode", "view", "when", "place", "click"]].notna().all().all()     # no row without the contract
assert not canvas.duplicated(subset=["mode", "poly_id", "point_order"]).any()          # one vertex per shape per mode
# 6  CONVERT then WRITE
assert len(rows) == rows_at_build, f"{len(rows) - rows_at_build} rows were added after the section 5 snapshot"        # nothing was appended after the section 5 snapshot

canvas["lon"] = (canvas.x_px - W / 2) / DEG_PX
canvas["lat"] = (H_PX / 2 - canvas.y_px) / DEG_PX

# 1: invert the conversion and compare with the pixels
x_err = ((canvas.lon * DEG_PX + W / 2) - canvas.x_px).abs().max()
y_err = ((H_PX / 2 - canvas.lat * DEG_PX) - canvas.y_px).abs().max()
assert x_err < 1e-9, f"x round trip is off by {x_err:.2e} px; expected under 1e-9"
assert y_err < 1e-9, f"y round trip is off by {y_err:.2e} px; expected under 1e-9"

# 2: the range, derived from the constants
lon_lim, lat_lim = W / 2 / DEG_PX, H_PX / 2 / DEG_PX
assert canvas.lon.abs().max() <= lon_lim + 1e-9, f"lon reaches {canvas.lon.abs().max():.3f}; the limit is {lon_lim:.3f}"
assert canvas.lat.abs().max() <= lat_lim + 1e-9, f"lat reaches {canvas.lat.abs().max():.3f}; the limit is {lat_lim:.3f}"
assert canvas.lon.abs().max() < 180 and canvas.lat.abs().max() < 90, \
    f"lon reaches {canvas.lon.abs().max():.3f} (limit 180) and lat reaches {canvas.lat.abs().max():.3f} (limit 90)"


COLUMNS = ["layer", "poly_id", "point_order", "lat", "lon", "color", "mode", "view", "when", "place", "click"]
out = canvas[COLUMNS].copy()
z_by_color = z_table.groupby("color")["z"].max()
out["z"] = out["color"].map(z_by_color)
assert out["z"].notna().all()
assert not out.duplicated(subset=["mode", "poly_id", "point_order"]).any()
assert out[["mode", "view", "when", "place", "click"]].notna().all().all()
write_atomic(OUT / "probability_canvas.csv", out.to_csv(index=False))

check = pd.read_csv(OUT / "probability_canvas.csv", dtype={"color": str})
pd.testing.assert_frame_equal(check, out, check_exact=False, rtol=1e-9)
colors = sorted(out["color"].unique())
assert len(colors) == len(STACK), f"{len(colors)} colours in the CSV; STACK has {len(STACK)} colours"
items = "\n".join(f"      <color>#{c}</color>" for c in colors)

tps = f"""  <color-palette custom='true' name='Probability' type='regular'>
{items}
  </color-palette>
"""
write_atomic(OUT / "probability_palette.tps", tps)
assert tps.count("<color>") == len(colors), f"palette has {tps.count('<color>')} colours; expected {len(colors)}"
maps = "\n".join(f"            <map to='#{c.lower()}'>\n              <bucket>&quot;{c}&quot;</bucket>\n            </map>" for c in colors)
write_atomic(OUT / "probability_color_map.xml", maps)
assert maps.count("<map ") == len(colors), f"colour map has {maps.count('<map ')} entries; expected {len(colors)}"
