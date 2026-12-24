"""build_christmas_canvas.py: wk51 Stage 3. gifts.csv + headline.json -> canvas CSV, palette, color map

Complete except section 3: replace each ___ there. Run from this folder, venv active:
    python3 build_christmas_canvas.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLKIT = HERE.parent / "toolkit"
sys.path.insert(0, str(TOOLKIT))
sys.path.insert(0, str(HERE))

import pandas as pd

import christmas_art as art
from canvas_helpers import Canvas, nudge, contrast, validate_canvas, to_latlon, write_canvas, preview
from title_glyphs import TitleFont

# 0. Config ------------------------------------------------------------------
WEEK = HERE.name                                   # colour_step.py looks for this folder name
IN = Path.home() / "TableauData" / "christmas"     # where Stage 2 wrote
OUT = Path.home() / "TableauData" / WEEK
W, H_PX, DEG_PX, ROW_BUDGET = art.W, art.H, 10, 120_000
TITLE = "Sing it all, and the birds win"
CREDIT = "Created by Luis Pablo Martinez"
SOURCE_LINE = "Source: PNC Christmas Price Index 2026."
NOUN = {1: "partridges", 2: "turtle doves", 3: "French hens", 4: "calling birds", 5: "gold rings", 6: "geese",
        7: "swans", 8: "maids", 9: "ladies", 10: "lords", 11: "pipers", 12: "drummers"}
NAME = {1: "Partridge in a pear tree", 2: "Turtle doves", 3: "French hens", 4: "Calling birds", 5: "Gold rings",
        6: "Geese-a-laying", 7: "Swans-a-swimming", 8: "Maids-a-milking", 9: "Ladies dancing",
        10: "Lords-a-leaping", 11: "Pipers piping", 12: "Drummers drumming"}
KEYS = [f"day{d}" for d in range(1, 13)]
script = TitleFont(TOOLKIT / "fonts" / "BerkshireSwash-Regular.ttf")
regular = TitleFont(TOOLKIT / "fonts" / "Inter_24pt-Regular.ttf", steps=3)
bold = TitleFont(TOOLKIT / "fonts" / "Inter_24pt-Bold.ttf", steps=3)

# 1. Load the hand-off --------------------------------------------------------
gifts = pd.read_csv(IN / "gifts.csv")
HEAD = json.loads((IN / "headline.json").read_text())
assert gifts.day.tolist() == list(range(1, 13)), "gifts.csv: days moved"
assert abs(gifts.whole_song.sum() - HEAD["whole_song"]) < 0.005, "gifts.csv and headline.json disagree"
assert HEAD["birds"] > HEAD["performers"] > HEAD["rings"], "the title is no longer true"

# 2. Layout (pixels) -----------------------------------------------------------
ROW_TOP, ROW_STEP = 172, 49                        # first gift row, and the gap between rows
TITLE_X, TITLE_Y, SUB_Y, CREDIT_Y = 795, 80, 110, 139
NAME_X, PRICE_RIGHT = 858, 1180
CARD = (825, 734, PRICE_RIGHT, 766)                # x0, y0, x1, y1
SOURCE_Y = 788

# 3. YOURS: the data-driven parts ----------------------------------------------
# 3a. The y position of each of the 12 gift rows: row 0 sits at ROW_TOP, each next one ROW_STEP lower.
row_ys = [ROW_TOP + ROW_STEP * i for i in range(12)]

# 3b. Subtitle: "The whole song at 2026 prices: $223,603."  The number comes from HEAD.
subtitle = f"The whole song at 2026 prices: ${HEAD['whole_song']:,.0f}."


def price_text(dollars):
    """3c. 5162.16 -> "$5,162" (comma, no cents)."""
    return f"${dollars:,.0f}"


def card_text(r):
    """3d. One gift r, a dict with r["day"], r["items"], r["whole_song"], -> "42 swans, $80,325". Use NOUN and price_text."""
    return f"{r['items']} {NOUN[r['day']]}, {price_text(r['whole_song'])}"


def card_tags(key):
    """3e. When is a card drawn, and which gift does it belong to?
    `when` is "always" or "selected"; `place` is the gift key that opens it. Clicking the card itself closes it."""
    return dict(when="selected", place=key, click="none")


# 4. Draw ------------------------------------------------------------------------
shapes = art.build(gifts.share.tolist(), row_ys)
lids = art.lids(row_ys)
art_colors = sorted({color for _, color, _ in shapes})


def free_hex(base):
    """Text and card colors need their own level: nudge the blue channel until unused."""
    k, out = 1 if int(base[4:], 16) < 250 else -1, base
    while out in taken:
        out = nudge(out, k)
    taken.add(out)
    return out


taken = set(art_colors)
CARD_FILL = free_hex("FFF3E2")
CARD_INK = free_hex("14213D")
INK_CREAM = free_hex("FFF3E2")
INK_MUTED = free_hex("9FB0CF")
INK_GOLD = free_hex("F2B33D")
STACK = [(f"art{i:02d}", c) for i, c in enumerate(art_colors)]
LID_HEX = {c: free_hex(c) for c in sorted({c for _, c, _, _ in lids})}
STACK += [(f"lid{i:02d}", c) for i, c in enumerate(LID_HEX.values())]
STACK += [("cream", INK_CREAM), ("muted", INK_MUTED), ("gold", INK_GOLD), ("card", CARD_FILL), ("card_ink", CARD_INK)]
for ink in (INK_CREAM, INK_MUTED, INK_GOLD):
    assert contrast(ink, "14213D") >= 4.5, f"{ink} is too faint on the background"
assert contrast(CARD_INK, CARD_FILL) >= 4.5

canvas = Canvas({"art", "lid", "text", "card"})
for n, (ring, color, key) in enumerate(shapes):
    canvas.line(f"art:{n}", [p[0] for p in ring], [p[1] for p in ring], "art", color=color, click=key)

for n, (ring, color, key, when) in enumerate(lids):     # clicking an open box closes it
    canvas.line(f"lid:{n}", [p[0] for p in ring], [p[1] for p in ring], "lid", color=LID_HEX[color],
                place=key, when=when, click=key if when == "closed" else "none")

canvas.glyph_rows(script, "title", TITLE, TITLE_X, TITLE_Y, 40, "text", color=INK_CREAM)
canvas.glyph_rows(regular, "subtitle", subtitle, TITLE_X, SUB_Y, 15, "text", color=INK_MUTED)
canvas.glyph_rows(script, "credit", CREDIT, TITLE_X, CREDIT_Y, 22, "text", color=INK_GOLD)
canvas.glyph_rows(regular, "source", SOURCE_LINE, CARD[0], SOURCE_Y, 12, "text", color=INK_MUTED)

for i, r in enumerate(gifts.to_dict("records")):
    key, y = KEYS[i], row_ys[i] + 6
    canvas.glyph_rows(regular, f"name{i}", NAME[r["day"]], NAME_X, y, 17, "text", color=INK_CREAM, click=key)
    canvas.glyph_rows(bold, f"price{i}", price_text(r["whole_song"]), PRICE_RIGHT, y + 2, 23, "text",
                      align="right", color=INK_CREAM, click=key)
    x0, y0, x1, y1 = CARD
    sentence = card_text(r)
    assert bold.width(sentence, 16) <= x1 - x0 - 20, f"card too wide: {sentence}"
    canvas.round_rect(f"card:{key}", x0, y0, x1, y1, 10, "card", color=CARD_FILL, **card_tags(key))
    canvas.glyph_rows(bold, f"card{i}", sentence, (x0 + x1) / 2, (y0 + y1) / 2 + 6, 16, "card",
                      align="center", color=CARD_INK, **card_tags(key))

# 5. Check, preview, write --------------------------------------------------------
df = pd.DataFrame(canvas.rows)
validate_canvas(df, layers={"art", "lid", "text", "card"}, whens=("always", "selected", "closed"), stack=STACK, W=W, H_PX=H_PX, row_budget=ROW_BUDGET,
                places_ok=KEYS, clicks_ok=KEYS, selectable=KEYS)


def shown(picked):
    """What Tableau's Show filter keeps: a closed lid disappears when its own gift is picked."""
    closed = df["when"] == "closed"
    part = df[~(closed & (df["place"] == picked))].copy()
    part.loc[part["when"] == "closed", "when"] = "always"
    return part


preview(HERE / "preview_base.png", shown("none"), STACK, W, H_PX)
preview(HERE / "preview_card.png", shown("day7"), STACK, W, H_PX, selected="day7")
out = to_latlon(df, W, H_PX, DEG_PX)
write_canvas(out, STACK, OUT, WEEK, "wk51 Christmas", order="z", expected_levels=len(STACK))
