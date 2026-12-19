# build_airlines_canvas.py  (Stage 3: canvas CSV, no analysis)
# Update the file with the current week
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
OUT  = Path.home() / "TableauData" / "wk49-airline-delays"    # same folder Stage 2 wrote to
HEAD    = json.loads((OUT / "headline.json").read_text())                        # headline.json, in OUT
DAYS = pd.read_csv(OUT / "days.csv", index_col="day")
BOARD = pd.read_csv(OUT / "board.csv")
CARD = pd.read_csv(OUT / "card.csv")
assert len(DAYS) == 4, f"expected 4 but got {len(DAYS)}"
assert DAYS["cancels_all"].sum() == 15417, f"expected 15417 but got {DAYS["cancels_all"].sum()}" 
assert list(DAYS["planes_all"]) == [4, 7, 40, 11], f"expected [4, 7, 40, 11] but got {list(DAYS["planes_all"])}"
assert len(BOARD) == 5, f"expected 5 but got {len(BOARD)}"
assert list(BOARD["rank"]) == [1, 2, 3, 4, 5], f"expected [1, 2, 3, 4, 5] but got {list(BOARD["rank"])}"
assert len(CARD) == 40, f"expected 40 but got {len(CARD)}"
TOOLKIT = HERE.parent / "toolkit"
BARLOW_XB_FILE = TOOLKIT / "fonts" / "BarlowCondensed-ExtraBold.ttf"
BARLOW_FILE = TOOLKIT / "fonts" / "BarlowCondensed-Medium.ttf"
ANTON_FILE = TOOLKIT / "fonts" / "Anton-Regular.ttf"
for f in (ANTON_FILE, BARLOW_FILE, BARLOW_XB_FILE):
    assert f.exists(), f"font missing: {f}"
W, H_PX = 1000, 1580
# --- 1  LAYOUT (px, y grows downward) ---
EYEBROW_X, EYEBROW_BASE             = 61, 64                # cell B2, C2
HERO_X, HERO_Y                      = 61, 120	            # B3, C3
TITLE_X, TITLE_BASE1, TITLE_BASE2	= 365, 190, 254	        # B4, C4, C5
CAPTION_BASE                        = 302	                # C6
TITLE_FLIP_W, TITLE_FLIP_H, TITLE_FLIP_GAP = 84, 132, 6     # F Layout!A3 text: 3 tiles 84x132, gap 6
STRIP_Y, STRIP_H	                = 354, 5	            # C7, E7
PANEL_X, PANEL_Y, PANEL_W, PANEL_H	= 40, 359, 920, 388	    # B8:E8
SLAB_X, SLAB_Y, SLAB_W, SLAB_H	    = 497, 389, 232, 368	# B9:E9
APRON_Y, APRON_H	                = 747, 10	            # C10, E10
BAND_Y, BAND_H	                    = 757, 124	            # C19, E19
CELL_Y, CELL_W, CELL_H	            = 765, 200, 108	        # C20, D20, E20
GROUND_H                            = 28                    # F Layout!E77
assert BAND_Y - (PANEL_Y + PANEL_H) == 10, f"expected 10 got {BAND_Y - (PANEL_Y + PANEL_H)}"
assert PANEL_Y + PANEL_H == APRON_Y

STAND_W, STAND_H	                                    = 38, 41	            # Stands and planes!B4:C4
PITCH_X, PITCH_Y	                                    = 40, 44	            # Stands and planes!B5:C5
PLANE_W, PLANE_H	                                    = 32, 35	            # Stands and planes!B6:C6
UNIT	                                                = 250	                # Stands and planes!B7
COLW, GAP                                              = 200, 26               # Stands and planes!B2:B3
COL_X = [61 + (COLW + GAP) * k for k in range(4)]   # Stands and planes!H10:H13
assert COL_X == [61, 287, 513, 739], f"expected [61, 287, 513, 739] but got {COL_X}"	# Stands and planes!H10:H13
STAND_DX, STAND_BASE_Y	                                = 1, 703	            # F Layout!B11 minus H10, and C11 plus 44 × 7
PLANE_DX, PLANE_BASE_Y	                                = 4, 706	            # Stands and planes!D18 and E18 formulas
LABEL_DX, LABEL_BASE	                                = 10, 791	            # F Layout!B21 minus B20, and C21
FLIP_W, FLIP_H, FLIP_Y	                                = 30, 46, 807	        # F Layout!A22 text and C22
HERO_FLIP_W, HERO_FLIP_H, HERO_FLIP_X, HERO_FLIP_Y	    = 40, 62, 522, 801      # F Layout!A28 text, B28, C28
STAND_LINE                                              = 2
CELL_LINE                                               = 3
assert STAND_W + 4 * PITCH_X == 198
assert STAND_H + 7 * PITCH_Y == 349
assert STAND_BASE_Y + STAND_H == 744

CARD_X, CARD_Y, CARD_W, CARD_H	                            = 61, 925, 878, 420	        # F Card!B2:B5
CARD_DAYS                                                   = [0,1,2,3]
ROW1_TOP, ROW_PITCH	                                        = 1027, 60	                # F Card!B6:B7
TILE_W, TILE_H	                                            = 32, 44	                # F Card!B8:C8
TILE_PITCH	                                                = 35	                    # F Card!B9
BAR_OFF, BAR_MAX, SCALE_MAX	                                = 118, 190, 553	            # F Card!B10:B12
ORIGIN_X0, DEST_X0, COUNT_EDGE	                            = 85, 510, 395	            # F Card!B13:B15
BAR_H, BAR_DY	                                            = 16, 14	                # F Layout!E38, and C38 minus C37
VALUE_DY	                                                = 34	                    # F Layout!C39 minus C37
CARD_TITLE_BASE	                                            = 965	                    # F Layout!C33
CLOSE_X, CLOSE_Y, CLOSE_W, CLOSE_H	                        = 879, 937, 40, 38	        # F Layout!B34:E34
DIV_X, DIV_Y, DIV_W, DIV_H	                                = 81, 985, 838, 2	        # F Layout!B35:E35
HEADER_BASE	                                                = 1015	                    # F Layout!C36
TICKER_X, TICKER_Y, TICKER_W, TICKER_H	                    = 61, 1389, 878, 62	        # F Layout!B68:E68
TICKER_LABEL_X, TICKER_LABEL_BASE, TICKER_CARRIER_BASE	    = 79, 1411, 1439	        # F Layout!B69, C69, C70
LEG_X, LEG_AMBER_Y, LEG_GREY_Y, LEG_W, LEG_H	            = 61, 1463, 1497, 30, 33	# F Layout!B71:E71, C73
LEG_TEXT_X, LEG_BASE1, LEG_BASE2	                        = 102, 1486, 1520	        # F Layout!B72, C72, C74
SOURCE_X, SOURCE_BASE	                                    = 939, 1560	                # F Layout!B75, C75
ROW_BUDGET                                                  = 190000
assert CARD_Y - (BAND_Y + BAND_H) == 44, f"expected 44 got {CARD_Y - (BAND_Y + BAND_H)}"
assert TICKER_Y - (CARD_Y + CARD_H) == 44, f"expected 44 got {TICKER_Y - (CARD_Y + CARD_H)}"
assert H_PX - SOURCE_BASE == 20, f"expected 20 got {H_PX - SOURCE_BASE}"
assert ROW1_TOP + 4 * ROW_PITCH + TILE_H == 1311, f"expected 1311 got {ROW1_TOP + 4 * ROW_PITCH + TILE_H}"


# 2  HELPERS: reuse from wk47
rows = []
LAYERS = ("ground", "tarmac", "stands", "planes", "day",
          "tiles", "text", "card", "ticker", "legend", "tower")
    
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

disc("t10", 100, 50, 10, "ground", n=10)
assert len(rows) == 10, f"disc rows: {len(rows)}"
assert (min(r["x_px"] for r in rows), max(r["x_px"] for r in rows)) == (90, 110)
# targets: y = 50 +/- 10 * sin(72 degrees) = 50 +/- 9.5106, so (40.4894, 59.5106)
assert (round(min(r["y_px"] for r in rows), 4), round(max(r["y_px"] for r in rows), 4)) == (40.4894, 59.5106), f"disc y runs {round(min(r["y_px"] for r in rows), 4)} to {round(max(r["y_px"] for r in rows), 4)}"
rows.clear()

def ellipse(key, cx, cy, rx, ry_up, ry_down, layer, n=72, **cols):
    """Ellipse with different heights above and below its centre, clamped to the canvas."""
    xs, ys = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        s = math.sin(a)
        xs.append(min(max(cx + rx * math.cos(a), 0), W))
        ys.append(min(max(cy + (ry_down if s > 0 else ry_up) * s, 0), H_PX))
    line(key, xs, ys, layer, **cols)
ellipse("t", 100, 100, 50, 20, 30, "ground")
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
pill("t", 100, 140, 50, 10, "ground")
assert len(rows) == 2 * (8 + 1), f"pill has {len(rows)} rows; expected {2 * (8 + 1)}"
assert (round(min(r["x_px"] for r in rows), 6), round(max(r["x_px"] for r in rows), 6)) == (100, 140)
assert (round(min(r["y_px"] for r in rows), 6), round(max(r["y_px"] for r in rows), 6)) == (45, 55)
rows.clear()
try:
    pill("t_bad", 100, 105, 50, 10, "ground")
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
glyph_rows(TITLE_FONT, "t", "I", 100, 200, 68, "ground", color="FFFFFF")
BARLOW = TitleFont(BARLOW_FILE, steps=1)
HEAD_FONT = TitleFont(BARLOW_XB_FILE, steps=4)
assert len({r["poly_id"] for r in rows}) == 1       # "I" has no counter: one ring
rows.clear()

NAME_FONT, BIG_FONT, SMALL_FONT = BARLOW, BARLOW, BARLOW      # the one place the fonts are chosen

def ring(key, x0, y0, x1, y1, t, layer, **cols):
    """Outline: four edge rectangles, t px thick."""
    rect(f"{key}:top",    x0,     y0,     x1,     y0 + t, layer, **cols)
    rect(f"{key}:bottom", x0,     y1 - t, x1,     y1,     layer, **cols)
    rect(f"{key}:left",   x0,    y0 + t,   x0 + t,    y1 - t,    layer, **cols)
    rect(f"{key}:right",  x1 - t,  y0 + t, x1,    y1 - t,    layer, **cols)
ring("t", 0, 0, 38, 41, 2, "ground")
assert len(rows) == 16, f"expected 16 got {len(rows)}"
assert min(r["x_px"] for r in rows) == 0, f"expected 0 got {min(r["x_px"] for r in rows)}"
assert max(r["x_px"] for r in rows) == 38, f"expected 38 got {max(r["x_px"] for r in rows)}"
assert min(r["y_px"] for r in rows) == 0, f"expected 0 got {min(r["y_px"] for r in rows)}"
assert max(r["y_px"] for r in rows) == 41, f"expected 38 got {max(r["y_px"] for r in rows)}"
rows.clear()

def rrect(key, x0, y0, x1, y1, r, layer, n=4, **cols):
    """Rounded rectangle: four corner arcs of radius r, n + 1 points each."""
    xs, ys = [], []
    # (corner centre x, corner centre y, start angle) clockwise from top-right
    for cx, cy, a0 in [(x1 - r, y0 + r, -math.pi / 2),
                       (x1 - r, y1 - r, 0),
                       (x0 + r, y1 - r, math.pi / 2),
                       (x0 + r, y0 + r, math.pi)]:
        for k in range(n + 1):
            a = a0 + (math.pi / 2) * k / n
            xs.append(cx + r * math.cos(a)); ys.append(cy + r * math.sin(a))
    line(key, xs, ys, layer, **cols)
rrect("t", 100, 50, 140, 90, 10, "ground")
assert len(rows) == 4 * (4 + 1), f"expected 20 got {len(rows)}"
assert min(r["x_px"] for r in rows) == 100, f"expected 100 got {min(r["x_px"] for r in rows)}"
assert max(r["x_px"] for r in rows) == 140, f"expected 140 got {max(r["x_px"] for r in rows)}"
assert min(r["y_px"] for r in rows) == 50, f"expected 50 got {min(r["y_px"] for r in rows)}"
assert max(r["y_px"] for r in rows) == 90, f"expected 90 got {max(r["y_px"] for r in rows)}"
rows.clear()
         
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
"ground": 	"2A3566",	    # ground top and PAGE
"ground_mid":	"4A120A",	# sky stop at y 1100
"ground_foot":	"140A08", 	# sky stop at y 1580
"slab":	"C81E18",       	# red slab behind Nov 13
"panel":	"221A40",   	# tarmac panel
"stand": 	"3A2A22",	    # stand outlines
"apron":	"2A2150",   	# apron edge
"strip":	"6B5A1A",	    # gold strip
"plane_us":	"FFB800",   	# amber planes
"plane_other":	"8E99A5",	# grey planes
"tile":	"5A4C66",	        # flip tile background
"cap_panel": "1E1A3A",
"seam":	"0F0B0A",	        # seam across each tile
"day_text":	"FFD23F",	    # day tile digits
"hero_text":	"FFB800",	# the "11×" hero
"text":	"F3E9DC",       	# main text
"text2":	"BDB0A8", 	    # secondary text
"text3": 	"D9CFC8",	    # tertiary text
"bar": "FF8A00"             # card bars, sampled from the sketch
}

# glow stops: px
GLOW_STOPS = ["2A3566","3F4A8C","6A5A9E","8F5F9E","B8668F","D9806A","F0A85C"]
# targets: 0.25 × 255 + 0.75 × 42 = 95.25, rounds to 95, hex 5F; 0.25 × 244 + 0.75 × 47 = 96, hex 60; 0.25 × 224 + 0.75 × 107 = 136, hex 88; "5F6088"
assert blend(PALETTE["text"], PALETTE["ground"], 1) == PALETTE["text"]
assert blend(PALETTE["text"], PALETTE["ground"], 0) == PALETTE["ground"]
assert blend(PALETTE["text"], PALETTE["ground"], .8) == "CBC5C4"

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
assert round(contrast(PALETTE["text"], PALETTE["ground"]), 1) == 9.7, f"text on ground is {contrast(PALETTE['text'], PALETTE['ground']):.2f}, expected 9.7"
assert contrast(PALETTE["text2"], PALETTE["ground"]) >=4.5, f"text 2 on ground is {contrast(PALETTE['text2'], PALETTE['ground']):.2f}, needs 4.5"
assert contrast(PALETTE["text3"], PALETTE["ground"]) >= 4.5, f"text 3 on ground is {contrast(PALETTE['text3'], PALETTE['ground']):.2f}, needs 4.5"
assert contrast(PALETTE["day_text"], PALETTE["ground"]) >= 4.5, f"day text on ground is {contrast(PALETTE['day_text'], PALETTE['ground']):.2f}, needs 4.5"
assert contrast(PALETTE["hero_text"], PALETTE["ground"]) >= 4.5, f"hero text on ground is {contrast(PALETTE['hero_text'], PALETTE['ground']):.2f}, needs 4.5"
assert contrast(PALETTE["plane_other"], PALETTE["panel"]) >= 3.0, f"plane other on panel is {contrast(PALETTE['plane_other'], PALETTE['panel']):.2f}, needs 3.0"
assert contrast(PALETTE["plane_us"], PALETTE["slab"]) >= 3.0, f"plane us on slab is {contrast(PALETTE['plane_us'], PALETTE['slab']):.2f}, needs 3.0"
assert contrast(PALETTE["bar"], PALETTE["panel"]) >= 3.0, f"bar on panel is {contrast(PALETTE['bar'], PALETTE['panel']):.2f}, needs 3.0"
assert contrast(PALETTE["tile"], PALETTE["apron"]) >= 1.8, f"tile on apron is {contrast(PALETTE["tile"], PALETTE["apron"]):.2f}, needs 1.8"
assert contrast(PALETTE["day_text"], PALETTE["tile"]) >= 4.5, f"day_text on tile is {contrast(PALETTE["day_text"], PALETTE["tile"]):.2f}, needs 4.5"
assert contrast(PALETTE["hero_text"], PALETTE["tile"]) >= 4.5, f"hero_text on tile is {contrast(PALETTE["hero_text"], PALETTE["tile"]):.2f}, needs 4.5"
assert contrast(PALETTE["text3"], PALETTE["cap_panel"]) >= 4.5, f"text3 on cap_panel is {contrast(PALETTE["text3"], PALETTE["cap_panel"]):.2f}, needs 4.5"

UI_BACK = [("cap_panel", PALETTE["cap_panel"]), ("panel", PALETTE["panel"]),
            ("strip", PALETTE["strip"]), ("slab", PALETTE["slab"]),
            ("apron", PALETTE["apron"]), ("stand", PALETTE["stand"])]

UI_DATA = [("plane_grey",PALETTE["plane_other"]), ("plane_amber",PALETTE["plane_us"]), ("bar", PALETTE["bar"])]

UI_FRONT = [("tile",PALETTE["tile"]), ("seam", PALETTE["seam"]), ("day_text", PALETTE["day_text"]),
            ("hero_text", nudge(PALETTE["hero_text"], 1)), ("text", PALETTE["text"]), ("text2", PALETTE["text2"]),
            ("text3", PALETTE["text3"])]

GLOW_N, GLOW_POW = 90, 1.5
GLOW_CX, GLOW_CY, GLOW_RX, GLOW_RY_UP, GLOW_RY_DOWN = 500, 359, 760, 330, 430

def glow_color(t):
    """Colour at t (0 to 1) along GLOW_STOPS: pick the two stops around t, blend between them."""
    assert 0 <= t <= 1
    n = len(GLOW_STOPS) - 1
    i = min(int(t * n), n - 1)
    frac = t * n - i
    return blend(GLOW_STOPS[i + 1], GLOW_STOPS[i], frac)      # blend(fg, bg, alpha): alpha is the share of fg

assert glow_color(0) == "2A3566"
assert glow_color(1) == "F0A85C"

GLOW_COLORS = list(dict.fromkeys(glow_color((k / GLOW_N) ** GLOW_POW) for k in range(1, GLOW_N + 1)))
GLOW_COLORS = [c for c in GLOW_COLORS if c != PALETTE["ground"]]
SKY_LEVELS = [PALETTE["ground"]] + GLOW_COLORS

# one level per distinct color, kept in order (dict keys are unique and remember insertion order)
SKY = [(f"sky_{i}", hex_) for i, hex_ in enumerate(SKY_LEVELS)]

STACK = SKY + UI_BACK + UI_DATA + UI_FRONT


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
assert len(STACK) == 106, f"STACK has {len(STACK)} levels; expected 106"

# 3  draw order: first entry is the back, so it gets the highest z
Z = {name: len(STACK) - i for i, (name, hex_) in enumerate(STACK)}
z_table = pd.DataFrame({"color": [hex_ for _, hex_ in STACK],
                        "z":     [Z[name] for name, _ in STACK]})
assert Z["sky_0"] == len(STACK), "the back of the stack should have the highest z"
assert Z["text3"] == 1, "the front of the stack should have z = 1"

import matplotlib
matplotlib.use("Agg")                                   # draw to a file, no window
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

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

FLIP_GAP, FLIP_COMMA, HERO_COMMA = 4, 6, 9           # derived from F Layout!D22, D25, D28
FLIP_R, FLIP_SEAM, FLIP_PX = 4, 3, 0.85              # not in the sheet: corner radius, seam thickness, glyph size as a fraction of tile height
assert 3 * FLIP_W + 2 * FLIP_GAP == 98, f"expected 98 got {3 * FLIP_W + 2 * FLIP_GAP}"

def flip(key, txt, x, y, w, h, gap, layer, font, color, comma=0, **cols):
    """Row of flip tiles. Returns the x where the row ends. A ',' takes no tile, it widens the gap."""
    px = round(h * FLIP_PX)
    cx = x
    for i, ch in enumerate(txt):
        if ch == ",":
            gx = cx + (comma - gap) / 2              # centre of the widened gap
            glyph_rows(font, f"{key}:comma", ",", gx, y + h - 10, px, layer, align="center", color=color, **cols)
            cx += comma
            continue
        rrect(f"{key}:tile{i}", cx, y, cx + w, y + h, FLIP_R, layer, color=HEX["tile"], **cols)
        rect(f"{key}:seam{i}", cx, y + h / 2 - FLIP_SEAM / 2, cx + w, y + h / 2 + FLIP_SEAM / 2, layer, color=HEX["seam"], **cols)
        glyph_rows(font, f"{key}:g{i}", ch, cx + w / 2, y + h / 2 + 0.35 * px, px, layer, align="center", color=color, **cols)
        cx += w + gap
    return cx - gap                                   # no gap after the last tile
end = flip("t", "1,724", 100, 50, FLIP_W, FLIP_H, FLIP_GAP, "tiles", HEAD_FONT, HEX["day_text"], comma=FLIP_COMMA)
assert end == 100 + 138, f"expected 238 got {end}"
assert round(min(r["x_px"] for r in rows), 6) == 100, f"expected 100 got {round(min(r["x_px"] for r in rows), 6)}"
assert round(max(r["x_px"] for r in rows), 6) == 238, f"expected 238 got {round(max(r["x_px"] for r in rows), 6)}"
assert round(min(r["y_px"] for r in rows), 6) == 50, f"expected 50 got {round(min(r["y_px"] for r in rows), 6)}"
assert len({r["poly_id"] for r in rows}) == 4 + 4 + 4 + 1, "expected 4 tiles, 4 seams, 4 digits, 1 comma"
rows.clear()
# 3  LAYERS
rect("ground:base", 0, 0, W, H_PX, "ground", color=PALETTE["ground"])
drawn = {PALETTE["ground"]}
for k in range(1, GLOW_N + 1):
    col = glow_color((k / GLOW_N) ** GLOW_POW)
    if col in drawn:                        # rounding made a repeat: skip it, one ellipse per colour
        continue
    drawn.add(col)
    s = 1 - (k - 1) / GLOW_N                # outermost ellipse first, shrinking toward the horizon
    ellipse(f"ground:glow{k}", GLOW_CX, GLOW_CY, GLOW_RX * s, GLOW_RY_UP * s, GLOW_RY_DOWN * s, "ground", color=col)
SKY_ROWS = len(rows)
assert len(rows) == 4 + 72 * len(GLOW_COLORS), f"expected {4 + 72 * len(GLOW_COLORS)} got {len(rows)}"
assert len({r["poly_id"] for r in rows}) == 1 + len(GLOW_COLORS)
assert min(r["y_px"] for r in rows) == 0
assert max(r["y_px"] for r in rows) == 1580
assert len({r["color"] for r in rows}) == len(SKY_LEVELS)
assert rows[0]["color"] == PALETTE["ground"]


rect("panel", PANEL_X, PANEL_Y, PANEL_X + PANEL_W, PANEL_Y + PANEL_H, "tarmac", color=HEX["panel"])
rect("strip", PANEL_X, STRIP_Y, PANEL_X + PANEL_W, STRIP_Y + STRIP_H, "tarmac", color=HEX["strip"])
rect("slab", SLAB_X, SLAB_Y, SLAB_X + SLAB_W, SLAB_Y + SLAB_H, "tarmac", color=HEX["slab"])
rect("apron", PANEL_X, APRON_Y, PANEL_X + PANEL_W, APRON_Y + APRON_H, "tarmac", color=HEX["apron"])
assert len(rows) == SKY_ROWS + 16, f"expected {SKY_ROWS} + 16 got {len(rows)}"
assert APRON_Y + APRON_H == BAND_Y, f"expected {BAND_Y} got {APRON_Y + APRON_H}"
assert min(r["x_px"] for r in rows[SKY_ROWS:]) == 40, f"expected 40 got {min(r["x_px"] for r in rows[SKY_ROWS:])}"
assert max(r["x_px"] for r in rows[SKY_ROWS:]) == 960, f"expected 960 got {max(r["x_px"] for r in rows[SKY_ROWS:])}"

# right half, nose to tail, local px (0..PLANE_W, 0..PLANE_H)
HALF = [(16, 0), (19, 4), (19, 13), (32, 22), (32, 25),
        (19, 21), (19, 29), (25, 33), (25, 35)]
PLANE_PTS = HALF + [(16, 33)] + [(PLANE_W - x, y) for x, y in reversed(HALF[1:])]
assert len(PLANE_PTS) == 18, f"expected 18 got {len(PLANE_PTS)}"
PLANE_XS = [x for x, y in PLANE_PTS]
PLANE_YS = [y for x, y in PLANE_PTS]

assert min(PLANE_XS) == 0,       f"expected 0 got {min(PLANE_XS)}"
assert max(PLANE_XS) == PLANE_W, f"expected {PLANE_W} got {max(PLANE_XS)}"
assert min(PLANE_YS) == 0,       f"expected 0 got {min(PLANE_YS)}"
assert max(PLANE_YS) == PLANE_H, f"expected {PLANE_H} got {max(PLANE_YS)}"

for d in range(4):          # four day columns
    for r in range(8):      # eight rows, row 0 at the bottom
        for c in range(5):  # five stands across
            x0 = COL_X[d] + STAND_DX + PITCH_X * c
            x1 = x0 + STAND_W
            y0 = STAND_BASE_Y - PITCH_Y * r
            y1 = y0 + STAND_H
            ring(f"stand:{d}:{r}:{c}", x0, y0, x1, y1, STAND_LINE, "stands", color=HEX["stand"])  
stand_rows = [r for r in rows if r["layer"] == "stands"]
assert len(rows) == 2820 - 244 + SKY_ROWS, f"expected 2820 - 244 + {SKY_ROWS} got {len(rows)}"
assert len({r["poly_id"] for r in rows if r["layer"] == "stands"}) == 640, f"expected 640 got {len({r["poly_id"] for r in rows if r["layer"] == "stands"})}"
assert min(r["x_px"] for r in stand_rows) == 62, f"expected 62 got {min(r["x_px"] for r in stand_rows)}"
assert max(r["x_px"] for r in stand_rows) == 938, f"expected 938 got {max(r["x_px"] for r in stand_rows)}"
assert min(r["y_px"] for r in stand_rows) == 395, f"expected 395 got {min(r["y_px"] for r in stand_rows)}"
assert max(r["y_px"] for r in stand_rows) == 744, f"expected 744 got {max(r["y_px"] for r in stand_rows)}"

for d in range(4):
    n_all = int(DAYS["planes_all"].iloc[d])    # Stands and planes!B10:B13 equivalent
    n_us  = int(DAYS["planes_us"].iloc[d])
    for i in range(n_all):
        row, col = i//5, i%5                    # A18:C57 -> INT(i/5), MOD(i,5)
        x0 = COL_X[d] + PLANE_DX + PITCH_X * col          # D18 
        y0 = PLANE_BASE_Y - PITCH_Y * row                 # E18
        key = "amber" if i < n_us else "grey"             # F18
        line(f"plane:{d}:{i}",
             [x0 + px for px, py in PLANE_PTS],
             [y0 + py for px, py in PLANE_PTS],
             "planes", color=HEX[f"plane_{key}"])
plane_rows = [r for r in rows if r["layer"] == "planes"]
assert len(rows) == 3936 - 244 + SKY_ROWS, f"expected 3936 - 244 {SKY_ROWS} got {len(rows)}"
assert len({r["poly_id"] for r in plane_rows}) == 62, f"expected 62 got {len({r['poly_id'] for r in plane_rows})}"
amber = {r["poly_id"] for r in plane_rows if r["color"] == HEX["plane_amber"]}
grey  = {r["poly_id"] for r in plane_rows if r["color"] == HEX["plane_grey"]}
assert len(amber) == 50, f"expected 50 got {len(amber)}"
assert len(grey)  == 12, f"expected 12 got {len(grey)}"
first = [r for r in plane_rows if r["poly_id"] == "plane:2:0"]
last  = [r for r in plane_rows if r["poly_id"] == "plane:2:39"]
assert min(r["x_px"] for r in first) == 517 and min(r["y_px"] for r in first) == PLANE_BASE_Y
assert min(r["x_px"] for r in last)  == 677 and min(r["y_px"] for r in last)  == 398

rrect("band", PANEL_X, BAND_Y, PANEL_X + PANEL_W, BAND_Y + BAND_H, 10, "day", color=HEX["panel"])      # row 19
for d in range(4):                                                                                      # rows 20, 23, 26, 29
    rect(f"cell:{d}", COL_X[d], CELL_Y, COL_X[d] + CELL_W, CELL_Y + CELL_H, "day",
         color=HEX["apron"], click=DAYS.index[d])
for d in range(4):
    ring(f"cell_outline:{d}", COL_X[d] - CELL_LINE, CELL_Y - CELL_LINE,
         COL_X[d] + CELL_W + CELL_LINE, CELL_Y + CELL_H + CELL_LINE,
         CELL_LINE, "day", color=HEX["slab"], when="selected", place=DAYS.index[d])
ring_rows = [r for r in rows if r["poly_id"].startswith("cell_outline")]
assert len(ring_rows) == 4 * 16, f"expected 64 got {len(ring_rows)}"
assert {r["place"] for r in ring_rows} == set(DAYS.index), "one ring per day"
assert {r["when"] for r in ring_rows} == {"selected"}, "rings show only on selection"
cell_rows = [r for r in rows if r["layer"] == "day" and r["poly_id"].startswith("cell:")]

assert len(rows) == 3936 - 244 + SKY_ROWS + 20 + 16 + 4 * 16, f"expected 3936 - 244 + {SKY_ROWS} + 20 + 16 + 4 * 16 got {len(rows)}"
BASE_ROWS = len(rows)          # 10,128 (4,036 − 244 + 6,412)
assert len(cell_rows) == 4 * 4, f"expected 16 got {len(cell_rows)}"
assert min(r["x_px"] for r in cell_rows) == COL_X[0], f"expected {COL_X[0]} got {min(r["x_px"] for r in cell_rows)}"
assert max(r["x_px"] for r in cell_rows) == COL_X[3] + CELL_W, f"expected {COL_X[3] + CELL_W} got {max(r["x_px"] for r in cell_rows)}"
assert min(r["y_px"] for r in cell_rows) == CELL_Y, f"expected {CELL_Y} got {min(r["y_px"] for r in cell_rows)}"
assert max(r["y_px"] for r in cell_rows) == CELL_Y + CELL_H, f"expected {CELL_Y + CELL_H} got {max(r["y_px"] for r in cell_rows)}"
assert {r["click"] for r in cell_rows} == set(DAYS.index), f"expected {set(DAYS.index)} got {{r['click'] for r in cell_rows}}"

LABELS = [pd.to_datetime(day).strftime("%b %d").upper() for day in DAYS.index]   # "NOV 11" ...
for d in range(4):
    glyph_rows(NAME_FONT, f"label:{d}", LABELS[d], COL_X[d] + LABEL_DX, LABEL_BASE, 22, "text",
               color=HEX["text2"], click=DAYS.index[d])
label_rows = pd.DataFrame([r for r in rows if r["poly_id"].startswith("text:label:")])
label_shapes = sum(expect_shapes(t) for t in LABELS)          # N,O,V,1,1 = 5 each, so 20

check(label_rows, "day labels", label_shapes, 419,
      x=(COL_X[0] + LABEL_DX, COL_X[3] + CELL_W),
      y=(LABEL_BASE - 22, LABEL_BASE + 1),
      color=HEX["text2"])
assert set(label_rows["click"]) == set(DAYS.index), f"expected {set(DAYS.index)} got {set(label_rows['click'])}"
assert len(rows) == BASE_ROWS + len(label_rows), f"expected {BASE_ROWS + len(label_rows)} got {len(rows)}"

TOTAL_ENDS = []
for d in range(4):
    txt = f"{int(DAYS['cancels_all'].iloc[d]):,}"                 # "895", "1,724", "9,938", "2,860"
    if d == 2:                                                    # Nov 13 is the hero total, row 28
        end = flip(f"total:{d}", txt, HERO_FLIP_X, HERO_FLIP_Y, HERO_FLIP_W, HERO_FLIP_H, FLIP_GAP,
                   "tiles", HEAD_FONT, HEX["hero_text"], comma=HERO_COMMA, click=DAYS.index[d])
    else:                                                         # rows 22, 25, 31
        end = flip(f"total:{d}", txt, COL_X[d] + LABEL_DX, FLIP_Y, FLIP_W, FLIP_H, FLIP_GAP,
                   "tiles", HEAD_FONT, HEX["day_text"], comma=FLIP_COMMA, click=DAYS.index[d])
    TOTAL_ENDS.append(end)
tot  = pd.DataFrame([r for r in rows if r["layer"] == "tiles"])
hero = tot[tot["poly_id"].str.contains("total:2:")]            # Nov 13 only
rest = tot[~tot["poly_id"].str.contains("total:2:")]

check(tot,  "day totals", 48, 2390, y=(CELL_Y, CELL_Y + CELL_H))
check(hero, "hero total", 13, 740, y=(HERO_FLIP_Y, HERO_FLIP_Y + HERO_FLIP_H))
assert set(hero["color"]) == {HEX["tile"], HEX["seam"], HEX["hero_text"]}, f"hero colours: {set(hero['color'])}"
assert set(rest["color"]) == {HEX["tile"], HEX["seam"], HEX["day_text"]},  f"day colours: {set(rest['color'])}"
assert TOTAL_ENDS == [169, 435, 703, 887], f"expected [169, 435, 703, 887] got {TOTAL_ENDS}"

ratio = round(DAYS["cancels_all"].iloc[2] / DAYS["cancels_all"].iloc[0])      # 9938 / 895 = 11.1 -> 11
NUMERAL = f"{ratio}×"
assert NUMERAL == "11×", f"expected 11× got {NUMERAL}"
n_before = len(rows)
end = flip("hero", NUMERAL, HERO_X, HERO_Y, TITLE_FLIP_W, TITLE_FLIP_H, TITLE_FLIP_GAP,
           "tiles", HEAD_FONT, HEX["hero_text"])
numeral = pd.DataFrame(rows[n_before:])
print("numeral rows:", len(numeral), "shapes:", numeral["poly_id"].nunique())
check(numeral, "hero numeral", 9, 266, y=(HERO_Y, HERO_Y + TITLE_FLIP_H))
assert end == 325, f"expected 325 got {end}"
assert set(numeral["color"]) == {HEX["tile"], HEX["seam"], HEX["hero_text"]}, f"numeral colours: {set(numeral['color'])}"
assert ratio == round(HEAD["ratio_nov11"]), f"expected {round(HEAD['ratio_nov11'])} got {ratio}"

TITLE_LINES = ["THE DAY U.S. FLIGHTS", "WERE CANCELLED."]
TITLE_PX, TITLE_RIGHT = 66, 939
widths = [HEAD_FONT.width(t, TITLE_PX) for t in TITLE_LINES]
print("title widths:", [round(w) for w in widths], "room:", TITLE_RIGHT - TITLE_X)
assert max(widths) <= TITLE_RIGHT - TITLE_X, f"title is {max(widths):.0f} px wide; room is {TITLE_RIGHT - TITLE_X}"

n_before = len(rows)
for i, (t, base) in enumerate(zip(TITLE_LINES, [TITLE_BASE1, TITLE_BASE2])):
    glyph_rows(HEAD_FONT, f"title:{i}", t, TITLE_X, base, TITLE_PX, "text", color=HEX["text"])
title = pd.DataFrame(rows[n_before:])
print("title rows:", len(title), "shapes:", title["poly_id"].nunique())
check(title, "title", sum(expect_shapes(t) for t in TITLE_LINES), 2417,
      x=(TITLE_X, TITLE_RIGHT), y=(TITLE_BASE1 - 48, TITLE_BASE2 + 1), color=HEX["text"])

for d in CARD_DAYS:
    w = dict(when="selected", place=DAYS.index[d])
    rect(f"card:{d}:frame", CARD_X, CARD_Y, CARD_X + CARD_W, CARD_Y + CARD_H, "card", color=HEX["panel"], **w)
    glyph_rows(HEAD_FONT, f"card:{d}:title", f"{LABELS[d]} · TOP AIRPORTS", ORIGIN_X0, CARD_TITLE_BASE, 30,
               "card", color=HEX["text"], **w)
    rrect(f"card:{d}:close", CLOSE_X, CLOSE_Y, CLOSE_X + CLOSE_W, CLOSE_Y + CLOSE_H, FLIP_R, "card",
          color=HEX["tile"], click="All", **w)
    glyph_rows(HEAD_FONT, f"card:{d}:x", "×", CLOSE_X + CLOSE_W / 2, CLOSE_Y + CLOSE_H / 2 + 0.35 * 26, 26,
               "card", align="center", color=HEX["text"], click="All", **w)
    rect(f"card:{d}:divider", DIV_X, DIV_Y, DIV_X + DIV_W, DIV_Y + DIV_H, "card", color=HEX["stand"], **w)
    glyph_rows(HEAD_FONT, f"card:{d}:h_origin", "ORIGIN", ORIGIN_X0, HEADER_BASE, 18, "card", color=HEX["text2"], **w)
    glyph_rows(HEAD_FONT, f"card:{d}:h_dest", "DESTINATION", DEST_X0, HEADER_BASE, 18, "card", color=HEX["text2"], **w)

card = pd.DataFrame([r for r in rows if r["layer"] == "card"])
print("card rows:", len(card), "shapes:", card["poly_id"].nunique())
check(card, "card top", 38 * len(CARD_DAYS), 10662, x=(CARD_X, CARD_X + CARD_W), y=(CARD_Y, CARD_Y + CARD_H), when="selected")
assert set(card["place"]) == {DAYS.index[d] for d in CARD_DAYS}, f"card places: {set(card['place'])}"
assert (card.groupby("place")["poly_id"].nunique() == 38).all(), "each card has 38 shapes"
assert set(card["color"]) == {HEX["panel"], HEX["text"], HEX["tile"], HEX["stand"], HEX["text2"]}, f"card colours: {set(card['color'])}"
closer = card[card["poly_id"].str.contains(":close|:x:")]
assert (closer["click"] == "All").all(), "close button rows must all carry click=All"
assert set(card["click"]) == {"none", "All"}, f"card clicks: {set(card['click'])}"

SCALE_MAX_CHECK = int(CARD["cancelled"].max())
assert SCALE_MAX == SCALE_MAX_CHECK, f"expected {SCALE_MAX_CHECK} got {SCALE_MAX}"       # F Card: shared scale
assert TILE_PITCH - TILE_W == 3, f"expected 3 got {TILE_PITCH - TILE_W}"                  # gap between code tiles
COLS = {"origin": ORIGIN_X0, "destination": DEST_X0}
n_before = len(rows)
for d in CARD_DAYS:
    w = dict(when="selected", place=DAYS.index[d])
    for r in CARD[CARD["day"] == DAYS.index[d]].itertuples():
        x0 = COLS[r.direction]
        y  = ROW1_TOP + ROW_PITCH * (r.rank - 1)                                           # row top, F Layout C37, C40 ...
        key = f"card:{d}:{r.direction}:{r.rank}"
        flip(f"{key}:code", r.iata, x0, y, TILE_W, TILE_H, TILE_PITCH - TILE_W, "card", HEAD_FONT, HEX["day_text"], **w)
        rect(f"{key}:bar", x0 + BAR_OFF, y + BAR_DY, x0 + BAR_OFF + BAR_MAX * r.cancelled / SCALE_MAX, y + BAR_DY + BAR_H,
             "card", color=HEX["bar"], **w)                                               # width = 190 * value / 553, F Layout D38
        glyph_rows(HEAD_FONT, f"{key}:n", str(r.cancelled), x0 + COUNT_EDGE, y + VALUE_DY, 34, "card",
                   align="right", color=HEX["hero_text"], **w)                                   # right edge 480 and 905
cards = pd.DataFrame(rows[n_before:])

print("card rows:", len(cards), "shapes:", cards["poly_id"].nunique())
check(cards, "card rows", 10 * len(CARD) + sum(len(str(n)) for n in CARD["cancelled"]), 24469,
      x=(ORIGIN_X0, DEST_X0 + COUNT_EDGE), y=(ROW1_TOP, ROW1_TOP + 4 * ROW_PITCH + TILE_H), when="selected")
assert set(cards["place"]) == {DAYS.index[d] for d in CARD_DAYS}, "card rows places moved"
assert set(cards["color"]) == {HEX["tile"], HEX["seam"], HEX["day_text"], HEX["bar"], HEX["hero_text"]}, f"colours: {set(cards['color'])}"
bars = cards[cards["poly_id"].str.endswith(":bar")]
w_of = bars.groupby("poly_id")["x_px"].agg(lambda s: round(s.max() - s.min(), 1))
assert w_of["card:0:origin:1:bar"] == 14.4, f"MAD Nov 11 bar: {w_of['card:0:origin:1:bar']}"   # 190 * 42 / 553
assert w_of["card:2:origin:1:bar"] == 190.0, f"ORD origin bar: {w_of['card:2:origin:1:bar']}"
assert w_of["card:2:origin:5:bar"] == 112.0, f"CLT origin bar: {w_of['card:2:origin:5:bar']}"
assert w_of["card:2:destination:5:bar"] == 87.3, f"LAX destination bar: {w_of['card:2:destination:5:bar']}"

EYEBROW = "MAKEOVER MONDAY • WEEK 49 • US GROUNDED FLIGHTS"
EYEBROW_PX, EYEBROW_TRACK = 22, 2.0                 # F Layout!A2 note: 22 px; tracking 2 as in the sketch
ew = NAME_FONT.width(EYEBROW, EYEBROW_PX, EYEBROW_TRACK)
print("eyebrow width:", round(ew), "room:", TITLE_RIGHT - EYEBROW_X)
assert ew <= TITLE_RIGHT - EYEBROW_X, f"eyebrow is {ew:.0f} px wide; room is {TITLE_RIGHT - EYEBROW_X}"

n_before = len(rows)
glyph_rows(NAME_FONT, "eyebrow", EYEBROW, EYEBROW_X, EYEBROW_BASE, EYEBROW_PX, "text",
           tracking=EYEBROW_TRACK, color=HEX["text2"])
eyebrow = pd.DataFrame(rows[n_before:])
print("eyebrow rows:", len(eyebrow), "shapes:", eyebrow["poly_id"].nunique())
check(eyebrow, "eyebrow", expect_shapes(EYEBROW), 935,
      x=(EYEBROW_X, TITLE_RIGHT), y=(EYEBROW_BASE - 16, EYEBROW_BASE + 1), color=HEX["text2"])

# ---- ticker, legend, source (F Layout rows 68-75)
SHORT = [name.split()[0].upper() for name in BOARD["carrier"]]                  # "American Airlines" -> "AMERICAN"
assert SHORT == ["AMERICAN", "DELTA", "SOUTHWEST", "UNITED", "SKYWEST"], f"got {SHORT}"
TICKER_LABEL = f"{LABELS[2]} · MOST CANCELLED FLIGHTS BY CARRIER"
TICKER_TEXT  = "   ·   ".join(f"{s} {n:,}" for s, n in zip(SHORT, BOARD["cancelled"]))
tw = NAME_FONT.width(TICKER_TEXT, 21)
print("ticker text width:", round(tw), "room:", TICKER_W - 2 * (TICKER_LABEL_X - TICKER_X))
assert tw <= TICKER_W - 2 * (TICKER_LABEL_X - TICKER_X), f"ticker line is {tw:.0f} px wide"

n_before = len(rows)
rrect("ticker:frame", TICKER_X, TICKER_Y, TICKER_X + TICKER_W, TICKER_Y + TICKER_H, 6, "ticker", color=HEX["panel"])
glyph_rows(NAME_FONT, "ticker:label", TICKER_LABEL, TICKER_LABEL_X, TICKER_LABEL_BASE, 16, "ticker", tracking=1.5, color=HEX["text2"])
glyph_rows(NAME_FONT, "ticker:carriers", TICKER_TEXT, TICKER_LABEL_X, TICKER_CARRIER_BASE, 21, "ticker", color=HEX["text"])
tick = pd.DataFrame(rows[n_before:])
print("ticker rows:", len(tick), "shapes:", tick["poly_id"].nunique())
check(tick, "ticker", 1 + expect_shapes(TICKER_LABEL) + expect_shapes(TICKER_TEXT), 2206,
      x=(TICKER_X, TICKER_X + TICKER_W), y=(TICKER_Y, TICKER_Y + TICKER_H)) 
assert set(tick["color"]) == {HEX["panel"], HEX["text2"], HEX["text"]}

def mini_plane(key, x, y, w, h, color):
    line(key, [x + px * w / PLANE_W for px, py in PLANE_PTS], [y + py * h / PLANE_H for px, py in PLANE_PTS], "legend", color=color)

LEG1 = f"One plane = about {UNIT} cancelled flights. Amber: the flight touches the US."
LEG2 = "Grey: it does not."
n_before = len(rows)
mini_plane("legend:amber", LEG_X, LEG_AMBER_Y, LEG_W, LEG_H, HEX["plane_amber"])
mini_plane("legend:grey",  LEG_X, LEG_GREY_Y,  LEG_W, LEG_H, HEX["plane_grey"])
glyph_rows(NAME_FONT, "legend:t1", LEG1, LEG_TEXT_X, LEG_BASE1, 18, "legend", color=HEX["text3"])
glyph_rows(NAME_FONT, "legend:t2", LEG2, LEG_TEXT_X, LEG_BASE2, 18, "legend", color=HEX["text3"])
leg = pd.DataFrame(rows[n_before:])
print("legend rows:", len(leg), "shapes:", leg["poly_id"].nunique())
check(leg, "legend", 2 + expect_shapes(LEG1) + expect_shapes(LEG2), 2058,
      x=(LEG_X, TICKER_X + TICKER_W), y=(LEG_AMBER_Y, LEG_GREY_Y + LEG_H + 1))

SRC = "Source: FlightAware via Makeover Monday, 11–14 Nov 2026. Top 100 per day."
n_before = len(rows)
glyph_rows(NAME_FONT, "source", SRC, SOURCE_X, SOURCE_BASE, 15, "text", align="right", color=HEX["text2"])
src = pd.DataFrame(rows[n_before:])
print("source rows:", len(src), "shapes:", src["poly_id"].nunique())
check(src, "source", expect_shapes(SRC), 1528, x=(SOURCE_X - NAME_FONT.width(SRC, 15) - 1, SOURCE_X + 1),
      y=(SOURCE_BASE - 12, SOURCE_BASE + 4), color=HEX["text2"])
assert set(leg["color"]) == {HEX["plane_amber"], HEX["plane_grey"], HEX["text3"]}

CREDIT1, CREDIT2 = "Created by", "Luis Pablo Martinez"
CREDIT_GAP = 8
n_before = len(rows)
glyph_rows(NAME_FONT, "credit:by", CREDIT1, LEG_X, SOURCE_BASE, 15, "text", color=HEX["text2"])
name_x = LEG_X + NAME_FONT.width(CREDIT1, 15) + CREDIT_GAP
glyph_rows(HEAD_FONT, "credit:name", CREDIT2, name_x, SOURCE_BASE, 30, "text", color=HEX["text"])
cred = pd.DataFrame(rows[n_before:])
end_x = name_x + HEAD_FONT.width(CREDIT2, 30)
src_x0 = SOURCE_X - NAME_FONT.width(SRC, 15)
print("credit rows:", len(cred), "shapes:", cred["poly_id"].nunique(), "ends:", round(end_x), "source starts:", round(src_x0))
assert end_x < src_x0 - 20
check(cred, "credit", expect_shapes(CREDIT1) + expect_shapes(CREDIT2), 1788,
      x=(LEG_X, end_x + 1), y=(SOURCE_BASE - 23, SOURCE_BASE + 4))
assert set(cred["color"]) == {HEX["text2"], HEX["text"]}

CAPTION = f"{int(DAYS['cancels_all'].iloc[2]):,} flights cancelled on November 13. {round(HEAD['us_share_nov13'] * 100)}% were US based."
cw = round(NAME_FONT.width(CAPTION, 22))
rrect("capbox", TITLE_X - 12, CAPTION_BASE - 24, TITLE_X + cw + 12, CAPTION_BASE + 12, 6, "ground", color=HEX["cap_panel"])
n_before = len(rows)
glyph_rows(NAME_FONT, "caption", CAPTION, TITLE_X, CAPTION_BASE, 22, "text", color=HEX["text3"])
cap = pd.DataFrame(rows[n_before:])
print("caption width:", round(NAME_FONT.width(CAPTION, 22)), "room:", TITLE_RIGHT - TITLE_X)
print("caption rows:", len(cap), "shapes:", cap["poly_id"].nunique())
assert NAME_FONT.width(CAPTION, 22) <= TITLE_RIGHT - TITLE_X
check(cap, "caption", expect_shapes(CAPTION) + 2 * CAPTION.count("%"), 1397,
      x=(TITLE_X, TITLE_RIGHT), y=(CAPTION_BASE - 16, CAPTION_BASE + 5), color=HEX["text3"])

TW = dict(when="idle")
TOWER_RECTS = [("mast", 498.5, 991, 501.5, 1047, "strip"), ("roofcap", 473, 1047, 527, 1055, "apron"), ("roof", 447, 1055, 553, 1065, "apron"), ("shaft", 492, 1125, 508, 1305, "stand"), 
               ("base", 458, 1277, 542, 1305, "apron"), ("door", 493, 1287, 507, 1305, "seam"), ("ground", 61, 1305, 939, 1345, "apron")]
# each entry: (key, x0, y0, x1, y1, colour name), typed from F Tower
n_before = len(rows)
for key, x0, y0, x1, y1, c in TOWER_RECTS:
    rect(f"tower:{key}", x0, y0, x1, y1, "tower", color=HEX[c], **TW)
line("tower:cab",   [453, 547, 535, 465], [1065, 1065, 1101, 1101], "tower", color=HEX["stand"], **TW)
line("tower:skirt", [492, 508, 535, 465], [1125, 1125, 1101, 1101], "tower", color=HEX["apron"], **TW)
disc("tower:beacon", 500, 989, 5, "tower", color=HEX["slab"], **TW)
for i in range(5):
    rect(f"tower:win:{i}", 462 + 16 * i, 1073, 474 + 16 * i, 1089, "tower",
         color=HEX["plane_amber"] if i in (0, 2, 3) else HEX["seam"], **TW)
for i in range(11):
    disc(f"tower:light:{i}", 101 + 80 * i, 1321, 2.5, "tower", color=HEX["plane_amber"], **TW)
glyph_rows(NAME_FONT, "tower:prompt", "CLICK A DATE TO SEE ITS BUSIEST AIRPORTS", 500, 1338, 16, "tower",
           tracking=2.0, align="center", color=HEX["text2"], **TW)
tower = pd.DataFrame(rows[n_before:])
print("tower rows:", len(tower), "shapes:", tower["poly_id"].nunique())
check(tower, "tower", 59, 960, x=(61, 939), y=(984, 1345), when="idle")
assert set(tower["color"]) == {HEX[c] for c in ("strip", "apron", "stand", "seam", "slab", "plane_amber", "text2")}
assert (tower["place"] == "none").all()

preview(HERE / "preview_base.png")
assert (HERE / "preview_base.png").exists()
preview(HERE / "preview_card.png", selected=DAYS.index[2])
for d in (0, 1, 3):
    preview(HERE / f"preview_card_{d}.png", selected=DAYS.index[d])
# ---- Section 4: whole-canvas asserts ----
canvas = pd.DataFrame(rows)

# 4a. no duplicate points  [worked]
KEY = ["mode", "poly_id", "point_order"]
dups = canvas.duplicated(KEY)
assert not dups.any(), canvas[dups].head()

# 4b. no NaN in the columns Tableau needs on every row
CONTRACT = ["layer", "poly_id", "point_order", "x_px", "y_px", "color", "mode", "view", "when", "place", "click"]         # which columns must never be empty? check your row dict
assert canvas[CONTRACT].notna().all().all(), canvas[CONTRACT].isna().sum()

# 4c. vocabulary: every value is one you defined
assert set(canvas["layer"])  <= set(LAYERS)    # which tuple holds the layers?
assert set(canvas["mode"])   <= {"main"}       # your mode values
assert set(canvas["when"]) <= {"always", "selected", "idle"} # your when values

# 4d. places and click targets are ones you defined  [worked]
PLACE_OK = set(DAYS.index) | {"none"}
CLICK_OK = set(DAYS.index) | {"All", "none"}
assert set(canvas["place"].dropna()) <= PLACE_OK, set(canvas["place"].dropna()) - PLACE_OK
assert set(canvas["click"].dropna()) <= CLICK_OK, set(canvas["click"].dropna()) -  CLICK_OK    # which constant holds the click targets?

# 4e. every place a click can open has "selected" rows
sel = canvas[canvas["when"] == "selected"]
assert set(sel["place"]) == set(DAYS.index), set(DAYS.index) ^ set(sel["place"])        # every date opens a card
day_clicks = set(canvas["click"]) & set(DAYS.index)
assert day_clicks <= set(sel["place"]), day_clicks - set(sel["place"])                  # no dead clicks
idle = canvas[canvas["when"] == "idle"]
assert set(idle["layer"]) == {"tower"}, set(idle["layer"])                              # idle shows only the tower

# 4f. colors: used and defined must match in both directions
used = set(canvas["color"])
defined = set(z_table["color"])    # every color your design defines
assert used <= defined, used - defined     # drawn, but never defined
assert defined <= used, defined - used     # defined, but never drawn

# 4g. nothing off the poster  [worked]
assert canvas["x_px"].between(0, W).all(), canvas[~canvas["x_px"].between(0, W)].head()
assert canvas["y_px"].between(0, H_PX).all(), canvas[~canvas["y_px"].between(0, H_PX)].head()

# 4h. no degenerate shapes: every polygon has at least 3 points, and point_order runs 1..n
sizes = canvas.groupby("poly_id").agg(n=("point_order", "size"), top=("point_order", "max"))
assert (sizes["n"] >= 3).all(), sizes[sizes["n"] < 3].head()
assert (sizes["n"] == sizes["top"]).all(), "point_order has gaps or repeats"

print(canvas.groupby("layer").size())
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
assert (out["lat"].min(), out["lat"].max()) == (-19.75, 19.75)    # half the height in degrees, both signs
print("5a pass")

# 5b. z from the stack, then the final column order
COLUMNS = ["layer", "poly_id", "point_order", "lat", "lon", "color", "mode", "view", "when", "place", "click"]
out = out[COLUMNS].copy()
z_by_color = z_table.groupby("color")["z"].max()
out["z"] = out["color"].map(z_by_color)
assert out["z"].notna().all(), out[out["z"].isna()]["color"].unique()
assert out["z"].between(1, len(STACK)).all()
assert len(out) == len(canvas)

CSV_PATH = OUT / "airlines_canvas.csv"
write_atomic(CSV_PATH, out.to_csv(index=False))
back = pd.read_csv(CSV_PATH, dtype={"color": str}, keep_default_na=False)
pd.testing.assert_frame_equal(back, out.reset_index(drop=True))
print(f"5b pass: {len(back):,} rows written to {CSV_PATH.name}")

# 5c. palette and color map, one entry per color in the CSV
colors = sorted(out["color"].unique())
assert len(colors) == len(STACK) == 106, f"{len(colors)} colours in the CSV; STACK has {len(STACK)}"
assert set(colors) == set(z_table["color"])
assert all(c == c.upper() and len(c) == 6 for c in colors)

items = "\n".join(f"      <color>#{c}</color>" for c in colors)
tps = f"""  <color-palette custom='true' name='Airlines' type='regular'>
{items}
  </color-palette>
"""
write_atomic(OUT / "airlines_palette.tps", tps)
assert tps.count("<color>") == len(colors), f"palette has {tps.count('<color>')} colours; expected {len(colors)}"

maps = "\n".join(f"            <map to='#{c.lower()}'>\n              <bucket>&quot;{c}&quot;</bucket>\n            </map>" for c in colors)
write_atomic(OUT / "airlines_color_map.xml", maps)
assert maps.count("<map ") == len(colors), f"colour map has {maps.count('<map ')} entries; expected {len(colors)}"
print(f"5c pass: {len(colors)} colours in the palette and the map")
