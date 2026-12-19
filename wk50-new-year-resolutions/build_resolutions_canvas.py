"""
build_resolutions_canvas.py stage 3: canvas csv, no analysis
"""

# build_resolutions_canvas.py  (Stage 3: canvas CSV, no analysis)

# 0  CONFIG
import json, sys, math
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent.parent / "toolkit"))
from stage_helpers import write_atomic, load_tables, lock
from canvas_helpers import (Canvas, blend, luminance, contrast,
                            z_levels, z_by_color, tag_and_copy, boxes_overlap, wrap_lines, clip_convex)
from title_glyphs import TitleFont

HERE = Path(__file__).parent
OUT = Path.home() / "TableauData" / "wk50-new-year-resolutions"      # Stage 2 wrote here
CANVAS_OUT = OUT / "canvas"                                         # this build writes here, so load_tables never sees it
CANVAS_OUT.mkdir(exist_ok=True)

HEAD = json.loads((OUT / "headline.json").read_text())
T = load_tables(OUT, {"daily": 13, "humor_by_gender": 2})        # row counts, typed by hand
daily, humor = T["daily"], T["humor_by_gender"]

lock("rows", HEAD["rows"], 5002)
lock("peak two days", HEAD["peak_two_days"], 2801)
lock("humor male pct", HEAD["humor_male_pct"], 25.5, tol=0.05)
lock("humor female pct", HEAD["humor_female_pct"], 14.8, tol=0.05)
lock("humor ratio", HEAD["humor_ratio"], 1.7, tol=0.05)
lock("daily counts", list(daily["tweets"]), [23, 70, 107, 71, 59, 142, 237, 256, 478, 383, 1529, 1272, 375])
lock("daily total", int(daily["tweets"].sum()), HEAD["rows"])

BALL_STYLE = "full"                     # "full" or "stylized": the one place it is chosen
assert BALL_STYLE in ("full", "stylized")
N_STEPS = 7                             # step 0..6; the same column drives the click and the Pages versions

W, H_PX = 1000, 1500
DEG_PX = 40
assert W / 2 / DEG_PX < 180 and H_PX / 2 / DEG_PX < 90        # what MAKEPOINT accepts

for f in ("BarlowCondensed-Medium.ttf", "BarlowCondensed-ExtraBold.ttf"):
    assert (HERE.parent / "toolkit" / "fonts" / f).exists(), f"font missing: {f}"
    
# 1  PALETTE, derived colours, and the z-stack
PALETTE = {"page": "4A3008", "ink": "FFF8E6", "mute": "EBDDB0", "gold": "FFC21A", "on gold": "050505",
           "ball 0": "FFF6C8", "ball 1": "FFE27A", "ball 2": "FFC219", "ball 3": "E09A00",
           "ball 4": "B07400", "ball 5": "7A4C00", "ball 6": "4A2D00", "ball 7": "2A1A00",
           "cell off": "7A6420", "stripe": "3A2400", "spec": "FFFDF0", "face ink": "050506", "amber": "F2922E"}
P = PALETTE

pane        = blend(P["amber"], P["page"], .5)               # the phone glass: gold at 50 percent over the page
pane_edge   = blend(P["ink"], pane, .5)                     # the bright strip along its top edge: 50 percent
bubble      = blend(P["on gold"], pane, .65)                    # smoked glass: gold colour at 65 percent over the pane
bubble_edge = blend(P["ink"], bubble, .3)                   # 30 percent
pane_line = blend(P["ink"], pane,.38)       # the glass rim, 38 percent like board J
divider   = blend(P["ink"], pane, .40)       # nudged from the rim: a different hex, so its own level
notch     = blend(P["on gold"], pane, .5)
glow = [blend(P["gold"], P["page"], a) for a in (0.12, 0.22, 0.38)]       # the three halo rings, outermost first

NB = 24                                           # rings per blob Predict 24 blobs * 3 rings = 72
BLOBS = [("a", "FFD86B", .50, 60, 60, 300),       # name, tint, strongest alpha, cx, cy, radius
         ("b", "FF8A4C", .50, 960, 520, 330),
         ("c", "C98A12", .30, 500, 1500, 360)]
BLOB_STACK = []
for nm, tint, peak, bx, by, br in BLOBS:
    for i in range(NB):
        alpha = peak * (i + 1) / NB                   # BLANK 1: ring i, i runs 0 to NB-1. The faintest ring is 0, and the innermost must reach peak.
        BLOB_STACK.append((f"blob_{nm}{i}", blend(tint, P["page"], alpha)))


assert blend(P["gold"], P["page"], 1) == P["gold"]
assert contrast(P["ink"], bubble) >= 12                     # print it first, then type the floor
assert contrast(P["on gold"], P["gold"]) >= 12
assert contrast(P["ink"], pane) >= 4.5
assert contrast(P["gold"], P["page"]) >= 7


STACK = [
    ("page",        P["page"]),
    *BLOB_STACK,
    ("glow_3",      glow[0]),  ("glow_2", glow[1]),  ("glow_1", glow[2]),
    ("pane_line",   pane_line),
    ("pane",        pane),
    ("pane_edge",   pane_edge),
    ("divider",     divider),
    ("notch",       notch),
    ("bubble_edge", bubble_edge),
    ("bubble",      bubble),
    ("ink",         P["ink"]),
    ("mute",        P["mute"]),
    ("cell_off",    P["cell off"]),
    ("gold",        P["gold"]),
    ("on_gold",     P["on gold"]),
    ("ball_7", P["ball 7"]), ("ball_6", P["ball 6"]), ("ball_5", P["ball 5"]), ("ball_4", P["ball 4"]),
    ("ball_3", P["ball 3"]), ("ball_2", P["ball 2"]), ("ball_1", P["ball 1"]), ("ball_0", P["ball 0"]),
    ("stripe", P["stripe"]),
    ("spec",   P["spec"]),
    ("face_ink", P["face ink"]),
]

HEX = dict(STACK)

# 2  LAYOUT AND THE HEADER
FONT_DIR = HERE.parent / "toolkit" / "fonts"
HEAD_FONT = TitleFont(FONT_DIR / "BarlowCondensed-ExtraBold.ttf", steps=2)
BODY_FONT = TitleFont(FONT_DIR / "BarlowCondensed-Medium.ttf", steps=1)
LAYERS = ("back", "pane", "chat", "ball", "text", "button")
cv = Canvas(LAYERS)

MARGIN, GAP = 40, 28
HALO_R = 113                                        # the ball's outer glow, from board J
BALL_CX, BALL_CY = W / 2, MARGIN + HALO_R
KICK_PX, HEAD_PX_MAX, SUB_PX, FOOT_PX, FOOT_LEAD = 24, 104, 30, 20, 25
KICK_TRACK = 3.36                                   # 0.14em at 24 px
PANE_X0, PANE_X1 = 170, 830                         # the phone is 660 wide
assert PANE_X1 - PANE_X0 == 660, f"expected 660 got {PANE_X1 - PANE_X0}"

KICKER = f'NEW YEAR\'S RESOLUTIONS · {HEAD["rows"]:,} TWEETS'
HEADS = [("", "10 DAYS", " TO NEW YEAR'S EVE", f'The group chat is open. {HEAD["rows"]:,} people already sent theirs.'),
         ("", f'{daily["tweets"].iloc[0]}', " TWEETS ON DEC 21", "Ten days out. Watch the count climb."),
         ("", f'{HEAD["peak_share_pct"]:.0f}%', " CAME IN TWO DAYS", f'Dec 31 and Jan 1 hold {HEAD["peak_two_days"]:,} of {HEAD["rows"]:,} tweets.'),
         ("MEN JOKE ", f'{HEAD["humor_ratio"]}×', " AS OFTEN", "Share of each gender's tweets labelled Humor.")]
HEAD_OF_STEP = [0, 0, 0, 1, 2, 3, 3]                # step 0..6 picks a headline
assert len(HEAD_OF_STEP) == N_STEPS
SOURCE = ('Source: Kaggle "New Year\'s Resolutions", US tweets, Dec 21, 2014 to Jan 2, 2015. '
          'Daily counts are rows in this file, not Twitter volume. Gender and category are labels from the file. '
          'Replies are a hand-picked sample, handles and hashtag removed.')
CREDIT = "Created by Luis Pablo Martinez"
CREDIT_GAP = 6
DESC = 6
HEAD_PX = HEAD_FONT.fit([pre + hot + post for pre, hot, post, sub in HEADS], W - 2 * MARGIN, HEAD_PX_MAX)
SOURCE_LINES = wrap_lines(BODY_FONT, SOURCE, FOOT_PX, 880)        # 880 px wide, as on the board

KICKER_BASE = BALL_CY + HALO_R + GAP + KICK_PX * BODY_FONT.cap
HEAD_BASE = KICKER_BASE + GAP + HEAD_PX * HEAD_FONT.cap
SUB_BASE  = HEAD_BASE + GAP + SUB_PX * BODY_FONT.cap
PANE_TOP    = SUB_BASE + GAP
FOOT_BASE = H_PX - MARGIN - FOOT_LEAD * len(SOURCE_LINES) - CREDIT_GAP    # first source line
CREDIT_BASE = FOOT_BASE - DESC + FOOT_LEAD * len(SOURCE_LINES)                                   # one lead below the last source line
PANE_BOTTOM = FOOT_BASE - FOOT_PX * BODY_FONT.cap - GAP
assert PANE_BOTTOM - PANE_TOP >= 800, f"expected 800 got {PANE_BOTTOM - PANE_TOP}"                # type the floor after you print it
for pre, hot, post, sub in HEADS:
    assert BODY_FONT.width(sub, SUB_PX) <= 780, f"subtitle too wide: {sub}"
    
static_from = len(cv.rows)
cv.glyph_rows(BODY_FONT, "kicker", KICKER, W / 2, KICKER_BASE, KICK_PX, "text", tracking=KICK_TRACK, align="center", color=HEX["mute"])
for i, line in enumerate(SOURCE_LINES):
    cv.glyph_rows(BODY_FONT, f"source_{i}", line, W / 2, FOOT_BASE + i * FOOT_LEAD, FOOT_PX, "text", align="center", color=HEX["mute"])
cv.glyph_rows(BODY_FONT, "credit", CREDIT, W / 2, CREDIT_BASE, FOOT_PX, "text", align="center", color=HEX["ink"])
static_to = len(cv.rows)
tag_and_copy(cv.rows, static_from, static_to, "step", range(N_STEPS))
for s in range(N_STEPS):
    pre, hot, post, sub = HEADS[HEAD_OF_STEP[s]]
    w_pre, w_hot, w_post = (HEAD_FONT.width(t, HEAD_PX) for t in (pre, hot, post))
    x0 = W / 2 - (w_pre + w_hot + w_post) / 2
    cv.glyph_rows(HEAD_FONT, f"head_pre_{s}", pre, x0, HEAD_BASE, HEAD_PX, "text", color=HEX["ink"], step=s)
    cv.glyph_rows(HEAD_FONT, f"head_hot_{s}", hot, x0 + w_pre, HEAD_BASE, HEAD_PX, "text", color=HEX["gold"], step=s)
    cv.glyph_rows(HEAD_FONT, f"head_post_{s}", post, x0 + w_pre + w_hot, HEAD_BASE, HEAD_PX, "text", color=HEX["ink"], step=s)
    cv.glyph_rows(BODY_FONT, f"sub_{s}", sub, W / 2, SUB_BASE, SUB_PX, "text", align="center", color=HEX["mute"], step=s)

df = pd.DataFrame(cv.rows)
head = df[df.poly_id.str.startswith(("text:head_", "text:sub_"))]
assert head.groupby("step").size().nunique() > 1
assert df["step"].nunique() == N_STEPS
kick = df[df.poly_id.str.startswith("text:kicker")]
assert kick.groupby("step").size().nunique() == 1        # every step got the same kicker

assert df.x_px.between(MARGIN - 1e-6, W - MARGIN + 1e-6).all()
assert df.y_px.between(MARGIN - 1e-6, H_PX - MARGIN + 1e-6).all()

# 2b  BACKDROP GLOW: stacked flat rings, clamped to the canvas
glow_from = len(cv.rows)
for nm, tint, peak, bx, by, br in BLOBS:
    for i in range(NB):
        r = br * (1 - i / NB)                   # BLANK 2: ring 0 is the full radius, and later rings shrink
        n = 48
        pts = [(bx + r * math.cos(2 * math.pi * k / n), by + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        cv.line(f"blob_{nm}{i}", [min(max(x, 0), W) for x, y in pts],          # BLANK 3: the right edge
                [min(max(y, 0), H_PX) for x, y in pts], "back", color=HEX[f"blob_{nm}{i}"])    # BLANK 4: the bottom edge
glow_to = len(cv.rows)
tag_and_copy(cv.rows, glow_from, glow_to, "step", range(N_STEPS))
blobs = df_blobs = [r for r in cv.rows[glow_from:glow_to]]
assert all(0 <= r["x_px"] <= W and 0 <= r["y_px"] <= H_PX for r in blobs), "glow left the canvas"

# 3  THE PHONE: glass pane, notch, header row, input row
PANE_R, PANE_LINE, PAD = 64, 2, 30
NOTCH_W, NOTCH_H, ICON_D, INPUT_H, BTN_D = 120, 22, 56, 64, 64
HINTS = ["Ask the group", "Listen in", "Days out: 10 to 4", "Days out: 3 to Jan 2",
         "What did they promise?", "Show me some", "Start over"]
assert len(HINTS) == N_STEPS

notch_y0  = PANE_TOP + 26                             # 26 px below the top edge
head_top  = notch_y0 + NOTCH_H + 16
icon_cx, icon_cy = PANE_X0 + PAD + ICON_D / 2, head_top + ICON_D / 2
divider_y = head_top + ICON_D + 12
in_y1     = PANE_BOTTOM - PAD
in_y0     = in_y1 - INPUT_H
btn_cx, btn_cy = PANE_X1 - PAD - BTN_D / 2, (in_y0 + in_y1) / 2
in_x0, in_x1   = PANE_X0 + PAD, btn_cx - BTN_D / 2 - 12
CHAT_TOP, CHAT_BOTTOM = divider_y + 14, in_y0 - 16
assert CHAT_BOTTOM - CHAT_TOP >= 600                  # print it first, then type a round floor
title_x    = icon_cx + ICON_D / 2 + 12
title_base = head_top + 4 + 30 * HEAD_FONT.cap
sub2_base  = title_base + 6 + 20 * BODY_FONT.cap                                         # 6 px below the title, plus a 20 px line's cap height
hint_base  = (in_y0 + in_y1) / 2 + 26 * BODY_FONT.cap / 2

pane_from = len(cv.rows)
cv.round_rect("pane_line", PANE_X0, PANE_TOP, PANE_X1, PANE_BOTTOM, PANE_R, "pane", color=HEX["pane_line"])
cv.round_rect("pane", PANE_X0 + PANE_LINE, PANE_TOP + PANE_LINE, PANE_X1 - PANE_LINE, PANE_BOTTOM - PANE_LINE, PANE_R - PANE_LINE, "pane", color=HEX["pane"])
cv.rect("pane_edge", PANE_X0 + PANE_R, PANE_TOP + PANE_LINE, PANE_X1 - PANE_R, PANE_TOP + PANE_LINE + 2, "pane", color=HEX["pane_edge"])
pane_poly = [(r["x_px"], r["y_px"]) for r in cv.rows if r["poly_id"] == "pane"]       # BLANK 1: the inner pane's key
glass = []                                        # (key, polygon, colour), only for rings that reach the pane
for nm, tint, peak, bx, by, br in BLOBS:
    for i in range(1, NB, 2):                     # every other ring
        r = br * (1 - i / NB)
        ring = [(bx + r * math.cos(2 * math.pi * k / 48), by + r * math.sin(2 * math.pi * k / 48)) for k in range(48)]
        piece = clip_convex(ring, pane_poly)            # BLANK 2: the shape to clip to
        if len(piece) >= 3:
            glass.append((f"glass_{nm}{i}", piece, blend(P["amber"], HEX[f"blob_{nm}{i}"], .5)))
at = [key for key, _ in STACK].index("pane") + 1      # BLANK 3: glass goes right after this stack entry
STACK[at:at] = [(key, col) for key, _, col in glass]
HEX.update(dict(STACK))
for key, piece, col in glass:
    cv.line(key, [p[0] for p in piece], [p[1] for p in piece], "pane", color=HEX[key])
print("glass pieces:", len(glass), sorted({k[6] for k, _, _ in glass}))
cv.round_rect("notch", W / 2 - NOTCH_W / 2, notch_y0, W / 2 + NOTCH_W / 2, notch_y0 + NOTCH_H, NOTCH_H / 2, "pane", color=HEX["notch"])
cv.glyph_rows(HEAD_FONT, "title", "NYE COUNTDOWN", title_x, title_base, 30, "text", color=HEX["ink"])
cv.glyph_rows(BODY_FONT, "title_sub", f'Group chat · {HEAD["rows"]:,} members', title_x, sub2_base, 20, "text", color=HEX["ink"])
cv.rect("divider", PANE_X0 + PAD, divider_y, PANE_X1 - PAD, divider_y + 1, "pane", color=HEX["divider"])
cv.round_rect("input_edge", in_x0, in_y0, in_x1, in_y1, INPUT_H / 2, "chat", color=HEX["bubble_edge"])
cv.round_rect("input", in_x0 + 1, in_y0 + 1, in_x1 - 1, in_y1 - 1, INPUT_H / 2 - 1, "chat", color=HEX["bubble"])
cv.disc("btn", btn_cx, btn_cy, BTN_D / 2, "button", n=24, color=HEX["gold"])
cv.line("btn_arrow", [btn_cx - 12, btn_cx + 2, btn_cx + 2, btn_cx + 14, btn_cx + 2, btn_cx + 2, btn_cx - 12],
        [btn_cy - 4, btn_cy - 4, btn_cy - 12, btn_cy, btn_cy + 12, btn_cy + 4, btn_cy + 4], "button", color=HEX["on_gold"])
pane_to = len(cv.rows)
tag_and_copy(cv.rows, pane_from, pane_to, "step", range(N_STEPS))

NEXT = {s: str((s + 1) % N_STEPS) for s in range(N_STEPS)}          # BLANK 1: the step a click moves to; step 6 wraps back to 0
for row in cv.rows[pane_from:]:
    if row["poly_id"] in ("btn", "btn_arrow", "input", "input_edge"):
        row["click"] = NEXT[row["step"]]                   # BLANK 2: which column holds this row's step?

for s in range(N_STEPS):
    cv.glyph_rows(BODY_FONT, f"hint_{s}", HINTS[s], in_x0 + 24, hint_base, 26, "text", color=HEX["mute"], step=s, click=NEXT[s])

# 4  THE BALL, part A: halo and shaded sphere
BALL_R = 84
HALO_RADII = (HALO_R, HALO_R - 11, HALO_R - 21)           # glow_3, glow_2, glow_1: outermost first
assert HALO_RADII[-1] > BALL_R
LIGHT = (-0.6, -0.8)                                      # unit vector toward the light
assert abs(math.hypot(*LIGHT) - 1) < 1e-9
LEVELS = list(range(8)) if BALL_STYLE == "full" else [7, 5, 3, 1]

def ball_level(k, R=BALL_R, cx0=BALL_CX, cy0=BALL_CY):
    """radius and centre of shading disc k for a ball of radius R centred at (cx0, cy0)"""
    r = R * (0.30 + 0.10 * k)
    pull = 0.7 * (R - r)
    return r, cx0 + pull * LIGHT[0], cy0 + pull * LIGHT[1]

back_to_front = sorted(LEVELS, reverse=True)
for a, b in zip(back_to_front, back_to_front[1:]):
    ra, xa, ya = ball_level(a)
    rb, xb, yb = ball_level(b)
    assert math.hypot(xb - xa, yb - ya) + rb <= ra + 1e-9, f"ball_{b} pokes out of ball_{a}"

ball_from = len(cv.rows)
for i, name in enumerate(("glow_3", "glow_2", "glow_1")):
    cv.disc(name, BALL_CX, BALL_CY, HALO_RADII[i], "back", n=48, color=HEX[name])
for k in back_to_front:
    r, cx, cy = ball_level(k)
    cv.disc(f"ball_{k}", cx, cy, r, "ball", n=48, color=HEX[f"ball_{k}"])
ball_to = len(cv.rows)
tag_and_copy(cv.rows, ball_from, ball_to, "step", range(N_STEPS))

# 4  THE BALL, part B: stripe, highlight, header icon
ICON_R = ICON_D / 2
partb_from = len(cv.rows)
LW, TILT = 2.4, -20                       # wire width in px, tilt of the ball's axis in degrees
t = math.radians(TILT)
R_IN = BALL_R - LW                        # outer edge of every wire must stay inside the ball
for i, off in enumerate((-0.5, 0.0, 0.5)):          # three latitude lines, as a fraction of the radius
    y0 = off * BALL_R
    rx = math.sqrt(R_IN ** 2 - y0 ** 2)               # BLANK 4: the ellipse that just fits inside R_IN
    wx, wy = BALL_CX - y0 * math.sin(t), BALL_CY + y0 * math.cos(t)    # centre slides along the tilted axis
    cv.arc_band(f"lat_{i}", wx, wy, rx, 0.28 * rx, 0, 180, LW, "ball", n=24, tilt_deg=TILT, color=HEX["stripe"])
cv.arc_band("meridian", BALL_CX, BALL_CY, 0.42 * BALL_R, R_IN - LW / 2, 0, 360, LW, "ball", n=48,
            tilt_deg=TILT, color=HEX["stripe"])      # BLANK 5: a full ring
for k, (dx, dy, r) in enumerate([(-84, -88, 13), (86, -60, 9), (78, 65, 13)]):
    cv.star(f"sparkle_{k}", BALL_CX + dx, BALL_CY + dy, r, "ball", color=HEX["spec"])
wires = [row for row in cv.rows[partb_from:] if row["poly_id"].startswith(("lat_", "meridian"))]
assert max(math.hypot(r["x_px"] - BALL_CX, r["y_px"] - BALL_CY) for r in wires) <= BALL_R, "a wire pokes out of the ball"   # BLANK 6
cv.disc("spec", BALL_CX + 0.5 * LIGHT[0] * BALL_R, BALL_CY + 0.5 * LIGHT[1] * BALL_R,
        0.11 * BALL_R, "ball", n=24, color=HEX["spec"])
for k in (7, 5, 3, 1):
    r, cx, cy = ball_level(k, ICON_R, icon_cx, icon_cy)
    cv.disc(f"icon_{k}", cx, cy, r, "ball", n=24, color=HEX[f"ball_{k}"])
cv.disc("icon_spec", icon_cx + 0.5 * LIGHT[0] * ICON_R, icon_cy + 0.5 * LIGHT[1] * ICON_R,
        0.11 * ICON_R, "ball", n=16, color=HEX["spec"])
partb_to = len(cv.rows)
tag_and_copy(cv.rows, partb_from, partb_to, "step", range(N_STEPS))

# 5  THE CHAT, part A: bubble shell, text bubbles, the two daily-count charts
AV, AV_GAP, BUB_R, BUB_PX, PAD_X, PAD_Y, BUB_GAP = 44, 12, 22, 30, 18, 12, 14
LABEL_PX, LABEL_H, LINE_H = 20, 26, 33
ROW_H, ROW_GAP, BAR_H, BAR_MAX, LAB_W = 34, 6, 28, 250, 150
chat_x0   = PANE_X0 + PAD
bub_x0    = chat_x0 + AV + AV_GAP
BUB_MAX_W = PANE_X1 - PAD - bub_x0
CHAT_H    = CHAT_BOTTOM - CHAT_TOP
NYE = pd.Timestamp("2014-12-31")

def day_label(d):
    days_out = (NYE - d).days
    if days_out >= 2: return f"{days_out} days · {d:%b} {d.day}"
    if days_out == 1: return f"1 day · {d:%b} {d.day}"
    if days_out == 0: return f"NYE · {d:%b} {d.day}"
    return f"{d:%b} {d.day}"

labels = [day_label(d) for d in pd.to_datetime(daily["tweet_date"])]
assert (labels[0], labels[10], labels[11]) == ("10 days · Dec 21", "NYE · Dec 31", "Jan 1")      # typed by hand from board J
peak = int(daily["tweets"].max())
ROWS = [(lab, int(n), i in (10, 11)) for i, (lab, n) in enumerate(zip(labels, daily["tweets"]))]

def text_bubble(label, av, txt, px=BUB_PX, solid=False, label_col="ink"):
    lh = round(1.1 * px)
    lines = wrap_lines(BODY_FONT, txt, px, min(470, BUB_MAX_W) - 2 * PAD_X)
    return dict(kind="text", label=label, av=av, lines=lines, px=px, lh=lh, solid=solid, label_col=label_col,
                h=len(lines) * lh + 2 * PAD_Y + (LABEL_H if label else 0),
                w=max(BODY_FONT.width(l, px, 0) for l in lines) + 2 * PAD_X)

def bar_bubble(label, av, rows):
    return dict(kind="bars", label=label, av=av, rows=rows, w=BUB_MAX_W, solid=False, label_col="ink",
                h=len(rows) * ROW_H + (len(rows) - 1) * ROW_GAP + 2 * PAD_Y + (LABEL_H if label else 0))

CELL_W, CELL_H, CELL_PX, CELL_PY = 18, 10, 22, 14                  # grid cell size and pitch
GRID_W, GRID_H = 10 * CELL_PX - (CELL_PX - CELL_W), 10 * CELL_PY - (CELL_PY - CELL_H)
FACE_S, PCT_PX, PCT_H, HU_TEXT_H = 54, 44, 50, 33

def lit(pct):
    return int(pct + 0.5)                                         # nearest whole bubble, halves round up

def humor_bubble(label, av, w_pct, m_pct):
    return dict(kind="humor", label=label, av=av, w=BUB_MAX_W, solid=False, label_col="ink",
                w_pct=w_pct, m_pct=m_pct, w_n=lit(w_pct), m_n=lit(m_pct),
                h=LABEL_H + 2 * PAD_Y + HU_TEXT_H + 10 + FACE_S + 8 + GRID_H + 8 + PCT_H)

LIT_W, LIT_M = lit(HEAD["humor_female_pct"]), lit(HEAD["humor_male_pct"])
assert (LIT_W, LIT_M) == (15, 26)                               # PREDICT: type before you read the printout

REPLIES = [("HUMOR · MALE", "throwing toast off the overpass"),
           ("HUMOR · FEMALE", "New Years resolution: be funnier. OH, WAIT. IMPOSSIBLE."),
           ("HUMOR · MALE", "I don't even remember 2014."),
           ("HUMOR · FEMALE", "New Year's Goal: teach my cat how to make coffee.")]

BUBBLES = [
    text_bubble("Countdown", "10", "Ball drops in 10 days. Resolutions due now."),                              # 0
    text_bubble(None, "10", "New Year's Eve is coming. What's your resolution?"),                              # 1
    text_bubble(None, "10", f'{HEAD["rows"]:,} people got theirs in early. Tap to listen in.'),                # 2
    bar_bubble("Tweets per day", "T", ROWS[:7]),                                                               # 3
    bar_bubble(None, "T", ROWS[7:]),                                                                           # 4
    text_bubble(None, None, f'Dec 31 and Jan 1: {HEAD["peak_two_days"]:,} of {HEAD["rows"]:,} tweets.',
                px=28, solid=True),                                                                            # 5
    humor_bubble("Humor", "HU", HEAD["humor_female_pct"], HEAD["humor_male_pct"]),                             # 6
] + [text_bubble(tag, "face", txt, px=26, label_col="gold") for tag, txt in REPLIES]                           # 7 to 10
NEWEST = [0, 1, 2, 3, 5, 6, 10]                                   # step -> newest bubble
assert len(NEWEST) == N_STEPS

FACE_DISCS = [(50, 50, 46, "ball_5"), (48, 48, 43, "ball_4"), (46, 46, 39, "ball_3"),
              (44, 44, 34, "ball_2"), (42, 42, 26, "ball_1"), (40, 39, 15, "ball_0")]   # x, y, radius in a 100-unit box

def face(key, cx, cy, size, s):
    u, ox, oy = size / 100, cx - size / 2, cy - size / 2
    for i, (fx, fy, fr, col) in enumerate(FACE_DISCS):
        cv.disc(f"{key}_f{i}", ox + fx * u, oy + fy * u, fr * u, "ball", n=24, step=s, color=HEX[col])
    for j, ex in enumerate((37, 63)):
        cv.disc(f"{key}_e{j}", ox + ex * u, oy + 46 * u, 5 * u, "ball", n=12, step=s, color=HEX["face_ink"])
    p0, p3 = (ox + 33 * u, oy + 62 * u), (ox + 67 * u, oy + 62 * u)
    p1, p2 = (ox + 44.3 * u, oy + 72 * u), (ox + 50 * u, oy + 72 * u)    # p2 mirrors p1 around the centre line x = 50
    cv.ribbon(f"{key}_smile", p0, p1, p2, p3, 2.5 * u, 10, "ball", step=s, color=HEX["face_ink"])
    cv.disc(f"{key}_hi", ox + 31 * u, oy + 26 * u, 5 * u, "ball", n=12, step=s, color=HEX["spec"])

def draw_humor(k, b, by0, x1, s):
    x_in, x_out = bub_x0 + PAD_X, x1 - PAD_X
    cv.glyph_rows(BODY_FONT, f"b{k}_hu", "One bubble is 1% of that gender's tweets.", x_in,
                  by0 + PAD_Y + 28 * BODY_FONT.cap, 28, "text", step=s, color=HEX["ink"])
    top = by0 + PAD_Y + HU_TEXT_H + 10
    gy0 = top + FACE_S + 8
    for side, name, n, pct in (("w", "WOMEN", b["w_n"], b["w_pct"]), ("m", "MEN", b["m_n"], b["m_pct"])):
        left = side == "w"
        gx0 = x_in if left else x_out - GRID_W
        fcx = x_in + FACE_S / 2 if left else x_out - FACE_S / 2
        face(f"b{k}_{side}face", fcx, top + FACE_S / 2, FACE_S, s)
        cv.glyph_rows(BODY_FONT, f"b{k}_{side}name", name, x_in + FACE_S + 8 if left else x_out - FACE_S - 8,
                      top + FACE_S / 2 + 22 * BODY_FONT.cap / 2, 22, "text", tracking=1.76,
                      align="left" if left else "right", step=s, color=HEX["mute"])
        for i in range(100):
            r, c = divmod(i, 10)
            cv.round_rect(f"b{k}_{side}c{i}", gx0 + c * CELL_PX, gy0 + r * CELL_PY,
                          gx0 + c * CELL_PX + CELL_W, gy0 + r * CELL_PY + CELL_H, 4, "chat", step=s,
                          color=HEX["gold" if i < n else "cell_off"])
        cv.glyph_rows(HEAD_FONT, f"b{k}_{side}pct", f"{pct}%", gx0 if left else x_out,
                      gy0 + GRID_H + 8 + PCT_PX * HEAD_FONT.cap, PCT_PX, "text",
                      align="left" if left else "right", step=s, color=HEX["gold"])

def draw_bubble(k, b, y0, y1, s):
    by0 = y0 + (LABEL_H if b["label"] else 0)
    cx, cy = chat_x0 + AV / 2, y1 - AV / 2
    if b["av"] == "face":
        face(f"b{k}_av", cx, cy, AV, s)
    elif b["av"]:
        cv.disc(f"b{k}_av", cx, cy, AV / 2, "chat", n=24, step=s, color=HEX["gold"])
        cv.glyph_rows(HEAD_FONT, f"b{k}_avt", b["av"], cx, cy + 22 * HEAD_FONT.cap / 2, 22, "text",
                      align="center", step=s, color=HEX["on_gold"])
    if b["label"]:
        cv.glyph_rows(BODY_FONT, f"b{k}_lab", b["label"], bub_x0, y0 + LABEL_PX * BODY_FONT.cap, LABEL_PX, "text",
                      step=s, color=HEX[b["label_col"]])
    x1 = bub_x0 + b["w"]
    if b["solid"]:
        cv.round_rect(f"b{k}_fill", bub_x0, by0, x1, y1, BUB_R, "chat", step=s, color=HEX["gold"])
    else:
        cv.round_rect(f"b{k}_edge", bub_x0, by0, x1, y1, BUB_R, "chat", step=s, color=HEX["bubble_edge"])
        cv.round_rect(f"b{k}_fill", bub_x0 + 1, by0 + 1, x1 - 1, y1 - 1, BUB_R - 1, "chat", step=s, color=HEX["bubble"])
    if b["kind"] == "text":
        ink = HEX["on_gold"] if b["solid"] else HEX["ink"]
        for i, ln in enumerate(b["lines"]):
            base = by0 + PAD_Y + i * b["lh"] + b["px"] * BODY_FONT.cap
            cv.glyph_rows(BODY_FONT, f"b{k}_t{i}", ln, bub_x0 + PAD_X, base, b["px"], "text", step=s, color=ink)
    elif b["kind"] == "bars":
        for i, (lab, n, hot) in enumerate(b["rows"]):
            mid = by0 + PAD_Y + i * (ROW_H + ROW_GAP) + ROW_H / 2
            bx0 = bub_x0 + PAD_X + LAB_W + 10
            w = max(6, round(n / peak * BAR_MAX))
            num_w = BODY_FONT.width(f"{n:,}", 24, 0)
            assert bx0 + w + 10 + num_w <= x1 - PAD_X, f"b{k} row {i}: number runs out of its bubble"
            cv.glyph_rows(BODY_FONT, f"b{k}_l{i}", lab, bub_x0 + PAD_X + LAB_W, mid + 22 * BODY_FONT.cap / 2, 22,
                          "text", align="right", step=s, color=HEX["mute"])
            cv.round_rect(f"b{k}_bar{i}", bx0, mid - BAR_H / 2, bx0 + w, mid + BAR_H / 2,
                          min(BAR_H / 2, w / 2), "chat", step=s, color=HEX["gold" if hot else "cell_off"])
            cv.glyph_rows(BODY_FONT, f"b{k}_n{i}", f"{n:,}", bx0 + w + 10, mid + 24 * BODY_FONT.cap / 2, 24,
                          "text", step=s, color=HEX["ink"])
    else:
        draw_humor(k, b, by0, x1, s)

def draw_chat(s, newest):
    shown, used = [], 0
    for k in range(newest, -1, -1):                       # newest first, walking back in time
        need = BUBBLES[k]["h"] + (BUB_GAP if shown else 0)
        if used + need > CHAT_H:                                          # it no longer fits: it has scrolled out
            break
        shown.append(k)
        used += need
    assert shown, f"step {s}: the newest bubble alone does not fit"
    y1 = CHAT_BOTTOM
    for k in shown:
        y0 = y1 - BUBBLES[k]["h"]
        assert y0 >= CHAT_TOP - 1e-6
        draw_bubble(k, BUBBLES[k], y0, y1, s)
        y1 = y0 - BUB_GAP
    return shown

SHOWN = [draw_chat(s, newest) for s, newest in enumerate(NEWEST)]
print([(k, round(b["h"])) for k, b in enumerate(BUBBLES)], round(CHAT_H))
assert SHOWN == [[0], [1, 0], [2, 1, 0], [3, 2, 1], [5, 4], [6, 5], [10, 9, 8, 7]]                                          # PREDICT, seven lists
by_step = pd.DataFrame(cv.rows).groupby("step").size()            # marks per step: what Tableau draws at once
assert by_step.max() <= 30_000                                       # print it first, then type a round ceiling                               # your PREDICT, typed before you read the printout

df = pd.DataFrame(cv.rows)
used, stacked = set(df.color), {h for _, h in STACK}
assert used <= stacked, f"drawn with no stack entry: {used - stacked}"
phone = df[df.poly_id.isin(["pane_line", "pane", "pane_edge", "notch"])]
assert phone.x_px.between(PANE_X0 - 1e-6, PANE_X1 + 1e-6).all()
assert phone.y_px.between(PANE_TOP - 1e-6, PANE_BOTTOM + 1e-6).all()
core = df[~df.poly_id.str.startswith("blob_")]
assert df["step"].notna().all()
assert core.x_px.between(MARGIN, W - MARGIN).all() and core.y_px.between(MARGIN, H_PX - MARGIN).all()

# 6  CONVERT, WRITE, PALETTE
Z = z_levels(STACK)
Z_BY_COLOR = z_by_color(STACK)
assert len({h for _, h in STACK}) == len(STACK), "two stack entries share a colour; nudge or merge"

out = pd.DataFrame(cv.rows)
out["lon"] = (out["x_px"] - W/2) / DEG_PX                # BLANK 1: which x_px is longitude 0?
out["lat"] = (H_PX/2 - out["y_px"]) / DEG_PX                # BLANK 2: which y_px is latitude 0? (y grows down, lat grows up)
back_x = out["lon"] * DEG_PX + W / 2
back_y = H_PX / 2 - out["lat"] * DEG_PX
assert (back_x - out["x_px"]).abs().max() < 1e-9
assert (back_y - out["y_px"]).abs().max() < 1e-9
assert (out["lon"].min(), out["lon"].max()) == (-12.5, 12.5)      # PREDICT 1
assert (out["lat"].min(), out["lat"].max()) == (-18.75, 18.75)

COLUMNS = ["layer", "poly_id", "point_order", "lat", "lon", "color", "mode", "view", "when", "place", "click", "step"]
out = out[COLUMNS].copy()
out["z"] = out["color"].map(Z_BY_COLOR)                         # BLANK 3: the dict from colour to level
assert out["z"].notna().all()
assert out["z"].between(1, len(STACK)).all()
assert set(out["color"]) == {h for name, h in STACK if name != "page"}, "a stack entry is never drawn, or a colour has no entry"
assert len(STACK) == 113                                # PREDICT 2

CSV_PATH = CANVAS_OUT / "resolutions_canvas.csv"
write_atomic(CSV_PATH, out.to_csv(index=False))
back = pd.read_csv(CSV_PATH, dtype={"color": str}, keep_default_na=False)
pd.testing.assert_frame_equal(back, out.reset_index(drop=True))
assert len(back) == 136497                                  # PREDICT 3
print(f"6 pass: {len(back):,} rows written to {CSV_PATH.name}")

# palette in Z order (a wk50 experiment, not yet tested in Tableau) and the colour map
colors = sorted(set(out["color"]), key=lambda c: Z_BY_COLOR[c])     # BLANK 4: back to front, by level
assert len(colors) == len(STACK) - 1
items = "\n".join(f"      <color>#{c}</color>" for c in colors)
tps = f"""  <color-palette custom='true' name='Resolutions' type='regular'>
{items}
  </color-palette>
"""
write_atomic(OUT / "resolutions_palette.tps", tps)
assert tps.count("<color>") == len(colors)
maps = "\n".join(f"            <map to='#{c.lower()}'>\n              <bucket>&quot;{c}&quot;</bucket>\n            </map>" for c in colors)
write_atomic(OUT / "resolutions_color_map.xml", maps)
assert maps.count("<map ") == len(colors)                       # BLANK 5
print(f"palette and map: {len(colors)} colours")
