#!/usr/bin/env python3
"""Draw the night skyline that runs around the covers as an SVG, 1 unit = 1 mm.

  tools/make_skyline.py OUT.svg [SEED]

Three rows of buildings, the nearest one darkest. Within a row the buildings
touch without overlapping, apart from single gaps that show the row behind.
All of them stand on the lower edge of the sheet, TRIM mm below the edge of the
board. A window is only drawn where it is completely clear of the rows in front.
"""

import math
import random
import sys

WIDTH = 700.0
TRIM = 16.0
HEIGHT = TRIM + 31.0
# far to near: colour, range of the roofs above the sheet's edge, the same for
# single towers, width range of a building, share of lit windows, window colours,
# share of gaps, width range of a gap
WARM = ["#f6c445", "#ffd97a", "#f2a93b", "#ffe9b0", "#ffd97a", "#bfe3ff"]
DIM = ["#a08d55", "#8a7f60", "#b09a5c"]
ROWS = [
    {"fill": (0x93, 0x98, 0xA6), "low": (13, 26), "tower": (30, 42), "w": (2.0, 5.5), "lit": 0.0, "colors": DIM, "gaps": 0.2, "gap": (1.5, 6.0)},
    {"fill": (0x5D, 0x61, 0x70), "low": (13, 29), "tower": (32, 42), "w": (2.0, 5.5), "lit": 0.12, "colors": DIM, "gaps": 0.12, "gap": (1.3, 4.0)},
    {"fill": (0x1B, 0x1C, 0x22), "low": (8, 21.5), "tower": (24, 31), "w": (2.4, 6.8), "lit": 0.3, "colors": WARM, "gaps": 0.12, "gap": (1.2, 3.6)},
]


def districts(rng):
    """0..1 along the panorama: a few dense quarters of different size, flat land between."""
    hills, x = [], rng.uniform(5, 25)
    while x < WIDTH:
        hills.append((x, rng.uniform(9, 30), rng.choice([0.35, 0.5, 0.65, 0.8, 1.0])))
        x += rng.uniform(28, 75)

    def at(x):
        return min(1.0, max(h * math.exp(-(((x - c) / w) ** 2)) for c, w, h in hills))

    return at


def building(rng, x, w, top, tall):
    """Outline as tiers (x, width, top), from the ground up, plus roof details."""
    tiers, extras = [(x, w, top)], []
    kind = rng.choices(["plain", "steps", "side", "slant", "box"], [4, 3 if w > 3.4 else 0, 2.2, 0.3, 3])[0]
    if kind == "steps":
        levels = rng.choice([1, 1, 2, 3]) if tall else 1
        cx, cw, ct = x, w, top
        for _ in range(levels):
            inset = cw * rng.uniform(0.12, 0.2)
            cx, cw, ct = cx + inset, cw - 2 * inset, ct + rng.uniform(0.9, 2.4) * (1.3 if tall else 0.7)
            tiers.append((cx, cw, ct))
    elif kind == "side":
        part = w * rng.uniform(0.35, 0.6)
        tiers.append((x if rng.random() < 0.5 else x + w - part, part, top + rng.uniform(0.8, 2.6)))
    elif kind == "slant":
        rise = min(w * 0.3, 1.6)
        a, b = (rise, 0) if rng.random() < 0.5 else (0, rise)
        extras.append([(x, top), (x, top + a), (x + w, top + b), (x + w, top)])
    elif kind == "box":
        part = w * rng.uniform(0.25, 0.5)
        tiers.append((x + (w - part) * rng.uniform(0.15, 0.85), part, top + rng.uniform(0.5, 1.0)))
    if kind != "slant" and rng.random() < (0.3 if tall else 0.06):
        bx, bw, bt = tiers[-1]
        c, h = bx + bw / 2, rng.uniform(2.0, 4.5) if tall else rng.uniform(1.0, 2.0)
        extras.append([(c - 0.32, bt), (c - 0.1, bt + h), (c + 0.1, bt + h), (c + 0.32, bt)])
    return tiers, extras


def windows(rng, tiers, row, clear):
    """Lit windows on one grid per building; clear(x0, x1) is the height hidden by the rows in front."""
    out = []
    x, w, _ = tiers[0]
    cw, ch = rng.choice([(0.7, 0.95), (0.75, 1.0), (0.9, 0.95), (0.75, 1.25)])
    ww, wh = cw * 0.56, ch * 0.52
    cols = int((w - 0.7) / cw)
    pad = (w - cols * cw + cw - ww) / 2
    mood = rng.choices([0.25, 0.7, 1.0, 1.7], [2, 3, 4, 2])[0]
    pattern = rng.choices(["scatter", "floors", "shafts"], [6, 2, 1])[0]
    shafts = {c for c in range(cols) if rng.random() < 0.3}
    roof = max(t for _, _, t in tiers)
    for r in range(int(roof / ch)):
        y = r * ch + 0.5
        floor = rng.random() < 0.16
        for c in range(cols):
            x0 = x + pad + c * cw
            # the tier this window lies in has to hold it with a margin
            if not any(tx + 0.3 <= x0 and x0 + ww <= tx + tw - 0.3 and y + wh <= t - 0.55 for tx, tw, t in tiers):
                continue
            if y < clear(x0 - 0.25, x0 + ww + 0.25) + 0.3:
                continue
            p = row["lit"] * mood
            if pattern == "floors":
                p = 0.75 if floor else p * 0.3
            elif pattern == "shafts":
                p = 0.6 if c in shafts else p * 0.2
            if rng.random() < p:
                out.append((x0, y, ww, wh, rng.choice(row["colors"])))
    return out


def main():
    out = sys.argv[1]
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 83)
    rows = []
    for row in ROWS:
        # every row has quarters of its own, so that they do not rise and fall together
        own, shared = districts(rng), (rows[0][2] if rows else None)
        profile = (lambda x, o=own, s=shared: o(x) if s is None else 0.45 * s(x) + 0.55 * o(x))
        x, items, last = 0.0, [], 0.0
        while x < WIDTH:
            lo, hi = row["w"]
            w = min(lo + (hi - lo) * rng.betavariate(1.6, 2.6), WIDTH - x)
            if WIDTH - x - w < lo:
                w = WIDTH - x
            if items and items[-1] is not None and rng.random() < row["gaps"]:
                x += rng.uniform(*row["gap"])
                items.append(None)
                continue
            p = profile(x + w / 2)
            tall = rng.random() < 0.05 + 0.2 * p
            lo, hi = row["tower" if tall else "low"]
            top = lo + (hi - lo) * (0.35 * p + 0.65 * rng.random())
            if abs(top - last) < 0.7:
                top += rng.choice([-1.1, 1.3])
            last = top
            shade = 1 + rng.uniform(-0.07, 0.07)
            fill = "#%02x%02x%02x" % tuple(min(255, round(c * shade)) for c in row["fill"])
            items.append((*building(rng, x, w, top, tall), fill))
            x += w
        rows.append((row, [i for i in items if i], own))

    limit = HEIGHT - 0.2
    highest = max(y for _, items, _ in rows for tiers, extras, _ in items for y in [t for *_, t in tiers] + [q[1] for e in extras for q in e])
    squeeze = min(1.0, limit / highest)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}mm" height="{HEIGHT}mm" viewBox="0 0 {WIDTH} {HEIGHT}">']
    n = lambda v: f"{v:.3f}".rstrip("0").rstrip(".")
    for i, (row, items, _) in enumerate(rows):
        front = [t for _, its, _ in rows[i + 1:] for tiers, extras, _ in its for t in tiers + [(e[0][0], e[-1][0] - e[0][0], max(q[1] for q in e)) for e in extras]]

        def clear(x0, x1):
            return max((t for tx, tw, t in front if tx < x1 and tx + tw > x0), default=0.0)

        svg.append("<g>")
        for tiers, extras, fill in items:
            shapes = []
            for tx, tw, t in tiers:
                # 0.06 mm wider, else the paper shines through the joints
                shapes.append(f"M{n(tx)} {HEIGHT}V{n(HEIGHT - t * squeeze)}H{n(tx + tw + 0.06)}V{HEIGHT}Z")
            for e in extras:
                # rooted a little below the roof
                pts = [(px, (py - (0.1 if py == e[0][1] else 0)) * squeeze) for px, py in e]
                shapes.append("M" + "L".join(f"{n(px)} {n(HEIGHT - py)}" for px, py in pts) + "Z")
            svg.append(f'<path fill="{fill}" d="{"".join(shapes)}"/>')
            for x0, y, ww, wh, color in windows(rng, tiers, row, clear) if row["lit"] else []:
                svg.append(f'<rect x="{n(x0)}" y="{n(HEIGHT - (y + wh) * squeeze)}" width="{n(ww)}" height="{n(wh * squeeze)}" fill="{color}"/>')
        svg.append("</g>")
    svg.append("</svg>")
    open(out, "w", encoding="utf-8").write("\n".join(svg) + "\n")
    print(out, f"squeeze {squeeze:.2f}, {len(svg)} shapes")


if __name__ == "__main__":
    main()
