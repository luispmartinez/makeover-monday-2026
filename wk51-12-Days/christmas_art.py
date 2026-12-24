"""christmas_art.py: wk51 drawing only (no numbers live here). Complete: nothing to fill in.

build(shares, row_ys) -> list of (ring, hex, key). ring = [(x, y), ...] in pixels, y grows down.
key is "day1".."day12" for that gift's stripe, ribbon and box (clickable), else "none".
The picture is flattened: no two shapes overlap, so Color order in Tableau cannot break it.
"""
import colorsys
import math
import re

import numpy as np
from scipy.spatial import Delaunay
from shapely import set_precision
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

W, H = 1300, 805
BG, CREAM, SKIN, HAIR, CORAL, DEEP, GOLD, MUTED = ("#14213D", "#FFF3E2", "#C98B66", "#2B1B1E",
                                                   "#E4604E", "#8E2F45", "#F2B33D", "#9FB0CF")
STRIPES = ["#1F8A7A", "#34A08C", "#52B5A0", "#74C7B3", "#F2B33D", "#97D6C4",
           "#BFE8DA", "#F7A58F", "#F08268", "#E4604E", "#C9485B", "#A43A63"]
CX = 360


def path(d):
    """SVG path (M L C Q Z, absolute) -> polygon."""
    tk = re.findall(r"[MLCQZ]|-?\d+\.?\d*", d)
    i, pts, cur, cmd = 0, [], None, None

    def point():
        nonlocal i
        v = np.array([float(tk[i]), float(tk[i + 1])])
        i += 2
        return v

    while i < len(tk):
        if tk[i] in "MLCQZ":
            cmd = tk[i]
            i += 1
        if cmd == "Z":
            break
        if cmd in "ML":
            cur = point()
            pts.append(cur)
        else:
            c = [cur] + [point() for _ in range(3 if cmd == "C" else 2)]
            n = len(c) - 1
            for u in np.linspace(0, 1, 14)[1:]:
                cur = sum(math.comb(n, k) * (1 - u) ** (n - k) * u ** k * c[k] for k in range(n + 1))
                pts.append(cur)
    return Polygon(pts)


def ell(x, y, rx, ry=None, n=28):
    ry = ry or rx
    return Polygon([(x + rx * math.cos(a), y + ry * math.sin(a))
                    for a in np.linspace(0, 2 * math.pi, n, endpoint=False)])


def shade(h, f):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(hue, min(1, max(0, light * f)), sat)
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


class Art:
    def __init__(self):
        self.rng = np.random.default_rng(7)
        self.shapes = []                                    # (polygon, hex, key) in paint order

    def emit(self, shape, color, key="none"):
        for g in getattr(shape, "geoms", [shape]):
            if g.geom_type == "Polygon" and g.area > 0.8:
                self.shapes.append((g, color, key))

    def facet(self, shape, color, size, amp=0.16, calm=None, key="none"):
        x0, y0, x1, y1 = shape.bounds
        ring = shape.exterior
        pts = list(ring.coords)[:-1]
        pts += [ring.interpolate(d).coords[0] for d in np.arange(0, ring.length, size)]
        for y in np.arange(y0, y1 + size, size * .87):
            for x in np.arange(x0, x1 + size, size):
                q = (x + self.rng.uniform(-.38, .38) * size, y + self.rng.uniform(-.38, .38) * size)
                if shape.contains(Point(q)):
                    pts.append(q)
        pts = np.array(pts)
        for t in Delaunay(pts).simplices:
            tri = Polygon(pts[t])
            c = tri.centroid
            light = 1 - ((c.x - x0) / (x1 - x0 + 1) + (c.y - y0) / (y1 - y0 + 1))
            a = amp * (calm(c.x) if calm else 1)
            level = max(-1, min(1, round(light * .9 + self.rng.uniform(-.8, .8))))
            self.emit(tri.intersection(shape), shade(color, 1 + a * level * .8), key)


def _line(pts, width):
    return LineString(pts).buffer(width)


def _bird(neck=0, tail=1):
    g = [ell(-4, 10, 26, 17), ell(20, -10 - neck, 11),
         Polygon([(8, 8), (16, -12 - neck), (28, -8 - neck), (22, 12)]),
         Polygon([(29, -13 - neck), (43, -8 - neck), (29, -5 - neck)]),
         Polygon([(-24, 4), (-48, -10 * tail), (-28, 18)])]
    return g + [_line([(-8, 26), (-10, 40)], 2.2), _line([(6, 26), (8, 40)], 2.2)]


def _ring(x, y):
    return ell(x, y, 17).difference(ell(x, y, 11))


def _person(skirt=False, leap=False):
    g = [ell(0, -32, 10)]
    g += [Polygon([(-6, -20), (6, -20), (24, 30), (-24, 30)])] if skirt else [Polygon([(-10, -20), (10, -20), (7, 14), (-7, 14)])]
    if leap:
        g += [_line([(-3, 12), (-30, 26), (-44, 20)], 4.5), _line([(3, 12), (26, 16), (42, 36)], 4.5),
              _line([(-6, -14), (-30, -30)], 3.5), _line([(6, -14), (30, -30)], 3.5)]
    else:
        g += [_line([(-6, -14), (-28, 0 if skirt else 8)], 3.5), _line([(6, -14), (28, -26 if skirt else 8)], 3.5)]
    if not skirt and not leap:
        g += [_line([(-5, 12), (-7, 40)], 4), _line([(5, 12), (7, 40)], 4)]
    return g


def _icons(art):
    """Real gift counts, 1 to 12, as small silhouettes behind the caroler."""
    doves = [scale(x, .62, .62, origin=(0, 0)) for g in _bird(0, 1.5)
             for x in [translate(g, -34, 8), scale(translate(g, -34, -34), -1, 1, origin=(0, 0))]]
    partridge = [ell(0, 16, 21, 23), ell(0, -2, 13, 15), _line([(0, -16), (5, -30)], 2.5),
                 Polygon([(5, -28), (26, -38), (18, -20)])]
    partridge += [scale(x, .55, .55, origin=(0, 0)) for x in [translate(g, -52, -40) for g in _bird()]]
    maid = [scale(x, .8, .8, origin=(0, 0)) for x in [translate(g, -18, 0) for g in _person(True)]]
    maid += [Polygon([(14, 10), (40, 10), (36, 34), (18, 34)]), _line([(16, 8), (27, -6), (38, 8)], 2)]
    goose = [ell(-6, 16, 32, 16), _line([(14, 12), (28, -4), (16, -20), (22, -34), (32, -32)], 6),
             Polygon([(34, -34), (46, -26), (32, -27)]), Polygon([(-30, 8), (-48, -14), (-12, 4)]),
             _line([(-44, 38), (-22, 33), (0, 38), (22, 33), (44, 38)], 1.8)]
    gifts = [partridge, doves,
             _bird(0, 2.4) + [ell(18, -23, 4), ell(25, -21, 3.5)],
             _bird(4, .4) + [_line([(32, -28), (44, -40)], 2), _line([(36, -18), (48, -22)], 2), ell(44, -40, 4)],
             [_ring(0, 0)],
             _bird(16) + [ell(-36, 36, 8, 11)],
             goose, maid, _person(True), _person(False, True),
             _person() + [_line([(26, 6), (44, 34)], 3), _line([(8, -28), (28, 8)], 2.5)],
             [Polygon([(-30, -6), (30, -6), (30, 26), (-30, 26)]), ell(0, -6, 30, 9), ell(0, 26, 30, 9),
              _line([(-38, -36), (-10, -10)], 2.5), _line([(38, -36), (10, -10)], 2.5), ell(-38, -36, 5), ell(38, -36, 5)]]
    keep = unary_union([box(268, 66, 452, 300), box(250, 240, 470, 410),
                        Polygon([(272, 400), (448, 400), (580, 700), (140, 700)]),
                        Polygon([(440, 400), (520, 400), (600, 320), (690, 170), (720, 170), (720, 716), (580, 716)]),
                        *[box(x - 24, y - 58, x + 40, y + 18)
                          for x, y in [(470, 212), (518, 162), (486, 100), (560, 96), (222, 180), (180, 120)]],
                        ell(360, 758, 252, 22), Polygon([(215, 700), (505, 700), (520, 760), (200, 760)])])

    def cells(xa, xb, ya, yb, step=33):
        for y in np.arange(ya, yb, step):
            for x in np.arange(xa, xb, step):
                if not keep.intersects(box(x - 15, y - 15, x + 15, y + 15)):
                    yield float(x), float(y)

    free, pocket = list(cells(24, 262, 96, 795)), list(cells(580, 690, 97, 330))
    need = sum(range(1, 12)) + 10
    assert len(pocket) >= 12 and len(free) >= need, (len(free), len(pocket))
    spread, k = (len(free) - need) // 10, 0
    for i, parts in enumerate(gifts):
        f = [.62, .5, .42][i] if i < 3 else (.75 if i == 4 else .33)
        base = scale(unary_union(parts), f, f, origin=(0, 0))
        color = "#8A7038" if i == 4 else ["#3A5A94", "#2F6E78"][i % 2]
        for n in range(i + 1):
            x, y = pocket[n] if i == 11 else free[k]
            k += 1
            moved = translate(base, x + (16 if i == 0 else 0), y)
            for g in getattr(moved, "geoms", [moved]):
                art.facet(g, color, 9, 0.3)
        k += 1 + spread


def _skirt(art, shares):
    """12 stripes whose AREA equals each gift's share. Returns the ribbon start points."""
    top, height, w1, w2 = 404, 296, 172, 430
    total, k = (w1 + w2) / 2 * height, (w2 - w1) / (2 * height)
    half = lambda h: (w1 + (w2 - w1) * h / height) / 2
    cum, mids, areas = 0, [], []
    for i, share in enumerate(shares):
        h0, h1 = [(-w1 + math.sqrt(w1 * w1 + 4 * k * min(f, 1) * total)) / (2 * k) for f in (cum, cum + share)]
        cum += share
        stripe = Polygon([(CX - half(h0), top + h0), (CX + half(h0), top + h0),
                          (CX + half(h1), top + h1), (CX - half(h1), top + h1)])
        art.facet(stripe, STRIPES[i], 34, 0.13, key=f"day{i + 1}")
        areas.append(stripe.area)
        mids.append((CX + half((h0 + h1) / 2), top + (h0 + h1) / 2))
    for a, share in zip(areas, shares):
        assert abs(a / sum(areas) - share) < 1e-6, "a stripe's area is not its share"
    return mids


def _ribbons(art, mids, row_ys):
    for i, ((mx, my), y) in enumerate(zip(mids, row_ys)):
        color, key = STRIPES[i], f"day{i + 1}"
        p = [np.array(q, float) for q in [(mx + 2, my), (mx + 90, my), (695, y), (804, y)]]
        u = np.linspace(0, 1, 37)[:, None]
        pt = (1 - u) ** 3 * p[0] + 3 * (1 - u) ** 2 * u * p[1] + 3 * (1 - u) * u ** 2 * p[2] + u ** 3 * p[3]
        d = np.gradient(pt, axis=0)
        normal = np.c_[-d[:, 1], d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]
        width = (0.8 + 2.6 * np.abs(np.cos(u[:, 0] * 3 * math.pi)))[:, None]
        a, b = pt + normal * width, pt - normal * width
        for j in range(36):
            twist = math.cos((j + .5) / 36 * 3 * math.pi) > 0
            art.emit(Polygon([a[j], a[j + 1], b[j + 1], b[j]]).buffer(0), shade(color, 1.12 if twist else 0.88), key)
        bx = 824                                            # box body only; lids are separate (see _lids)
        art.emit(box(bx - 17, y - 7, bx + 17, y + 18), color, key)
        art.emit(box(bx - 4, y - 7, bx + 4, y + 18), CREAM, key)


def _lids(row_ys):
    """A closed and an open lid for each gift. Tableau shows one or the other.

    Returns (ring, hex, key, when): when is "closed" (hidden once picked) or "selected" (the open box).
    """
    bx, out = 824, []
    for i, y in enumerate(row_ys):
        key, color = f"day{i + 1}", shade(STRIPES[i], 1.12)

        def lid():
            parts = [(box(bx - 20, y - 14, bx + 20, y - 4), color), (box(bx - 4, y - 14, bx + 4, y - 4), CREAM)]
            parts += [(Polygon([(bx, y - 14), (bx + s * 15, y - 26), (bx + s * 18, y - 18)]), CREAM) for s in (-1, 1)]
            return parts + [(ell(bx, y - 14, 4.5), CREAM)]

        opened = [(box(bx - 17, y - 7, bx + 17, y - 1), "#0C1630")]           # the dark inside
        for dx, up, r in [(-2, 10, 5), (9, 15, 4), (15, 6, 3)]:              # sparkles coming out
            sx, sy = bx + dx, y - up
            opened.append((Polygon([(sx, sy - r), (sx + r * .28, sy - r * .28), (sx + r, sy), (sx + r * .28, sy + r * .28),
                                    (sx, sy + r), (sx - r * .28, sy + r * .28), (sx - r, sy), (sx - r * .28, sy - r * .28)]), GOLD))
        for part, c in lid():                                                 # the lid, tipped up on its left edge
            tipped = translate(rotate(part, -24, origin=(bx - 20, y - 9)), -3, -4)
            opened.append((tipped, c))
        for when, parts in (("closed", lid()), ("selected", opened)):
            flat = _flatten([(p, c, key) for p, c in parts])
            out += [(list(p.exterior.coords)[:-1], c[1:], key, when) for p, c, _ in flat]
    return out


def _scene(art, shares, row_ys):
    facet, emit = art.facet, art.emit
    facet(box(0, 0, W, H), BG, 95, 0.42, calm=lambda x: 1 if x < 660 else 0.22)
    _icons(art)
    for _ in range(150):
        x, y, r = art.rng.uniform(0, W), art.rng.uniform(0, 800), art.rng.uniform(1.2, 3.4)
        if not (x > 700 and 60 < y < 800):
            emit(ell(x, y, r, r, 6), "#C9D6F0")
    wire = lambda x: 12 + 16 * abs(math.sin(x / 105))
    emit(LineString([(x, wire(x)) for x in np.linspace(-10, 1310, 300)]).buffer(1.2), "#4A6A5C")
    for j, x in enumerate(np.linspace(-10, 1310, 60)[1::2]):
        color, y = [CORAL, GOLD, "#52B5A0", CREAM][j % 4], wire(x) + 9
        emit(ell(x, y, 9, 12, 12), shade(color, .55))
        facet(ell(x, y, 5, 8, 10), color, 6, 0.2)
    emit(ell(CX, 758, 250, 17), "#0C1630")
    for dx in (-58, 26):
        facet(box(CX + dx + 6, 690, CX + dx + 28, 744), HAIR, 18)
        facet(path(f"M{CX+dx} 728 L{CX+dx+34} 728 Q{CX+dx+62} 730 {CX+dx+64} 748 L{CX+dx+58} 757 L{CX+dx} 757 Z"), CREAM, 20, 0.1)
    facet(path(f"M{CX-82} 150 C{CX-106} 230 {CX-96} 290 {CX-60} 292 L{CX+66} 292 C{CX+102} 288 {CX+108} 224 {CX+84} 150 Z"), HAIR, 26, 0.55)
    facet(path(f"M{CX-48} 262 C{CX-92} 274 {CX-92} 330 {CX-86} 404 L{CX+86} 404 C{CX+92} 330 {CX+92} 274 {CX+48} 262 Z"), CORAL, 30)
    facet(ell(CX, 188, 70, n=40), SKIN, 21, 0.17)
    facet(path(f"M{CX-70} 186 C{CX-70} 128 {CX-30} 112 {CX+12} 118 C{CX+56} 124 {CX+74} 152 {CX+70} 190 C{CX+40} 180 {CX+14} 160 {CX+6} 140 C{CX-10} 168 {CX-40} 182 {CX-70} 186 Z"), HAIR, 19, 0.55)
    facet(path(f"M{CX-76} 150 C{CX-72} 62 {CX+72} 62 {CX+76} 150 Z"), GOLD, 25, 0.2)
    facet(box(CX - 80, 136, CX + 80, 163), CREAM, 22, 0.1)
    facet(ell(CX, 76, 25), CREAM, 13, 0.14)
    for d in (-1, 1):
        emit(_line([(CX+d*38-12, 194), (CX+d*38-6, 188), (CX+d*38, 186), (CX+d*38+6, 188), (CX+d*38+12, 194)], 2.6), HAIR)
        facet(ell(CX + d * 45, 214, 12), "#D97A62", 10, 0.08)
    emit(ell(CX, 227, 14, 18), HAIR)
    emit(ell(CX, 238, 9, 5), CORAL)
    facet(path(f"M{CX+28} 286 L{CX+62} 280 L{CX+80} 362 L{CX+46} 370 Z"), CREAM, 22, 0.13)
    facet(path(f"M{CX-66} 250 C{CX-30} 274 {CX+30} 274 {CX+66} 250 L{CX+72} 278 C{CX+30} 308 {CX-30} 308 {CX-72} 278 Z"), CREAM, 22, 0.13)
    mids = _skirt(art, shares)
    for d in (-1, 1):
        p0, p1, p2 = np.array([CX + d * 66, 300]), np.array([CX + d * 124, 372]), np.array([CX + d * 62, 380])
        facet(_line([(1-u)**2*p0 + 2*(1-u)*u*p1 + u*u*p2 for u in np.linspace(0, 1, 16)], 17), DEEP, 19, 0.22)
    for d in (-1, 1):
        facet(path(f"M{CX} 330 Q{CX+d*38} 312 {CX+d*78} 326 L{CX+d*74} 392 Q{CX+d*38} 380 {CX} 397 Z"), CREAM, 30, 0.09)
        for j in range(3):
            emit(_line([(CX + d * 14, 341 + j * 14), (CX + d * 60, 337 + j * 14)], 1.6), MUTED)
        facet(ell(CX + d * 74, 380, 19), GOLD, 12, 0.18)
    for x, y, r, c in [(470, 212, 13, GOLD), (518, 162, 10, CREAM), (486, 100, 15, CORAL),
                       (560, 96, 9, "#74C7B3"), (222, 180, 11, "#74C7B3"), (180, 120, 14, GOLD)]:
        facet(ell(x, y, r, r * .74, 16), c, 9, 0.16)
        emit(_line([(x+r*.86, y-2), (x+r*.86, y-r*3.4), (x+r*2.1, y-r*2), (x+r*2.3, y-r*.8)], r * .14), c)
    _ribbons(art, mids, row_ys)


def _no_holes(poly):
    """A polygon with holes can't be one ring: cut it through the first hole until none are left."""
    if not poly.interiors:
        return [poly]
    x = Polygon(poly.interiors[0]).representative_point().x
    x0, y0, x1, y1 = poly.bounds
    out = []
    for half in (box(x0 - 1, y0 - 1, x, y1 + 1), box(x, y0 - 1, x1 + 1, y1 + 1)):
        part = poly.intersection(half)
        for g in getattr(part, "geoms", [part]):
            if g.geom_type == "Polygon" and not g.is_empty:
                out += _no_holes(g)
    return out


def _flatten(shapes):
    """Keep only what you can see: each shape minus everything painted after it, clipped to the page."""
    page = box(0, 0, W, H)
    polys = [set_precision(s[0], 0.01) for s in shapes]
    tree = STRtree(polys)
    out = []
    for i, (poly, (_, color, key)) in enumerate(zip(polys, shapes)):
        above = [polys[j] for j in tree.query(poly, predicate="intersects") if j > i]
        seen = poly.intersection(page)
        if above:
            seen = seen.difference(unary_union(above))
        for g in getattr(seen, "geoms", [seen]):
            if g.geom_type == "Polygon" and g.area > 0.8:
                out += [(h, color, key) for h in _no_holes(g) if h.area > 0.8]
    return out


def _fewer_colors(shapes, n):
    """Merge the closest colors, smallest area first, until n are left."""
    area = {}
    for poly, color, _ in shapes:
        area[color] = area.get(color, 0) + poly.area
    rgb = {c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) for c in area}
    into = {}
    live = sorted(area)
    while len(live) > n:
        _, a, b = min((np.linalg.norm(rgb[a] - rgb[b]) * math.sqrt(min(area[a], area[b])), a, b)
                      for i, a in enumerate(live) for b in live[i + 1:])
        keep, drop = (a, b) if area[a] >= area[b] else (b, a)
        area[keep] += area[drop]
        into[drop] = keep
        live.remove(drop)

    def final(c):
        while c in into:
            c = into[c]
        return c

    return [(p, final(c), k) for p, c, k in shapes]


def lids(row_ys):
    return _lids(list(row_ys))


def build(shares, row_ys, n_colors=56):
    assert len(shares) == 12 and len(row_ys) == 12, "need 12 shares and 12 row positions"
    assert abs(sum(shares) - 1) < 1e-9, f"shares add to {sum(shares)}"
    art = Art()
    _scene(art, list(shares), list(row_ys))
    flat = _fewer_colors(_flatten(art.shapes), n_colors)
    clamp = lambda v, hi: min(max(v, 0.0), hi)
    # grow each piece a hair so Tableau shows no seams between neighbours
    grown = [(p.buffer(0.35, join_style="mitre", mitre_limit=2), c, k) for p, c, k in flat]
    return [([(clamp(x, W), clamp(y, H)) for x, y in list(p.exterior.coords)[:-1]], c[1:], k) for p, c, k in grown]
