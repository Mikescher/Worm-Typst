#!/usr/bin/env python3
"""Draw variants of the night skyline around the covers as SVG, 1 unit = 1 mm.

  tools/skyline_variants.py OUTDIR [VARIANT ...]

Heights count from the lower edge of the sheet; the board ends at TRIM.
Landmarks stand at fixed places, buildings fill the space between them.
"""

import math
import random
import sys
from pathlib import Path

WIDTH, TRIM, HEIGHT = 700.0, 16.0, 47.0
FILL = {"far": "#9a9fac", "mid": "#5d6170", "front": "#1b1c22"}
PANE = {"mid": "#6d7181", "front": "#34363f"}
WATER, RIPPLE, WATERLINE = "#4a4e5b", "#6d7181", 18.0
LIGHT = {"mid": ["#b7a065", "#a99a6f"], "front": ["#f4c04d", "#ffd98a"]}

# district -> row -> roofs, towers, share of towers, share of gaps
DISTRICTS = {
    "downtown": {"far": ((19, 29), (33, 42), 0.32, 0.12), "mid": ((17, 28), (30, 39), 0.24, 0.08), "front": ((11, 21), (24, 31), 0.15, 0.08)},
    "town": {"far": ((14, 23), (27, 35), 0.1, 0.22), "mid": ((14, 23), (26, 32), 0.09, 0.14), "front": ((10, 19), (22, 26), 0.07, 0.1)},
    "docks": {"far": ((12, 18), (22, 28), 0.04, 0.35), "mid": ((12, 18.5), (21, 25), 0.05, 0.25), "front": ((9.5, 16.5), (18, 20), 0.06, 0.1)},
}


def num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def poly(points):
    return "M" + "L".join(f"{num(x)} {num(HEIGHT - y)}" for x, y in points) + "Z"


def box(x, y, w, h):
    return f"M{num(x)} {num(HEIGHT - y)}h{num(w)}v{num(-h)}h{num(-w)}z"


def disc(cx, cy, r):
    return f"M{num(cx - r)} {num(HEIGHT - cy)}a{num(r)} {num(r)} 0 1 0 {num(2 * r)} 0a{num(r)} {num(r)} 0 1 0 {num(-2 * r)} 0z"


class Row:
    def __init__(self, name):
        self.name, self.fills, self.strokes, self.panes, self.lights, self.water = name, [], [], [], [], []
        self.roof = [0.0] * int(WIDTH * 10 + 2)

    def solid(self, x, w, top, bottom=0.0):
        # a little wider, else the paper shines through the joints
        self.fills.append(box(x, bottom, w + 0.12, top - bottom))
        for i in range(max(0, int(x * 10)), min(len(self.roof), int((x + w) * 10) + 1)):
            self.roof[i] = max(self.roof[i], top)

    def shape(self, *paths):
        self.fills += paths

    def line(self, *points, w=0.28):
        self.strokes.append((w, "M" + "L".join(f"{num(x)} {num(HEIGHT - y)}" for x, y in points)))

    def lattice(self, a, b, wa, wb, n, w=0.2):
        """A truss from a to b, wa and wb wide at its ends."""
        (ax, ay), (bx, by) = a, b
        d = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / d, (bx - ax) / d
        at = lambda t, s: (ax + (bx - ax) * t + nx * s * (wa + (wb - wa) * t) / 2, ay + (by - ay) * t + ny * s * (wa + (wb - wa) * t) / 2)
        self.line(at(0, 1), at(1, 1), w=w * 1.4)
        self.line(at(0, -1), at(1, -1), w=w * 1.4)
        self.line(*[at(i / n, 1 if i % 2 else -1) for i in range(n + 1)], w=w)


# ---------------------------------------------------------------- windows


def facade(rng, row, x, w, top, style, bottom=0.0):
    """Windows on a strict grid. A building has one kind of window and one colour of light."""
    if row.name == "far":
        return
    kind = rng.choices(list(style["windows"]), list(style["windows"].values()))[0]
    if kind == "dark":
        return
    share = rng.choice(style["lit"])
    color = rng.choice(LIGHT[row.name])
    pw, ph, gx, gy = {"grid": (0.46, 0.62, 0.36, 0.5), "bands": (0.62, 0.42, 0.1, 0.62), "piers": (0.34, 0.86, 0.46, 0.16), "few": (0.46, 0.62, 0.36, 0.5)}[kind]
    k = style["scale"] * (0.85 if row.name == "mid" else 1)
    pw, ph, gx, gy = pw * k, ph * k, gx * k, gy * k
    side = 0.55 * k
    cols = int((w - 2 * side + gx) / (pw + gx))
    if cols < 2:
        return
    x0 = x + (w - cols * (pw + gx) + gx) / 2
    y = top - 0.95 * k - ph
    while y > bottom + 0.2:
        run = 0
        whole = kind != "few" and rng.random() < 0.05
        for c in range(cols):
            if run == 0 and rng.random() < share / 2:
                run = rng.choice([1, 2, 2, 3])
            on = whole or run > 0
            run = max(0, run - 1)
            if on:
                row.lights.append((color, x0 + c * (pw + gx), y, pw, ph))
            elif kind != "few" and style["panes"]:
                row.panes.append((x0 + c * (pw + gx), y, pw, ph))
        y -= ph + gy


# ---------------------------------------------------------------- buildings


def water_tower(row, cx, y):
    for dx in (-0.8, 0.8):
        row.line((cx + dx, y - 0.1), (cx + dx * 0.85, y + 1.5), w=0.24)
    row.line((cx - 0.8, y), (cx + 0.7, y + 1.4), w=0.16)
    row.line((cx + 0.8, y), (cx - 0.7, y + 1.4), w=0.16)
    row.shape(box(cx - 1, y + 1.4, 2, 1.9), poly([(cx - 1.2, y + 3.3), (cx, y + 4.2), (cx + 1.2, y + 3.3)]))


def building(rng, row, x, w, top, tall, style):
    roofs = {"flat": 4, "plant": 3, "parapet": 2, "setback": 2.5 if w > 3.6 else 0, "side": 1.5, "deco": style["deco"] * (6 if tall else 1) if w > 3.6 else 0}
    roof = rng.choices(list(roofs), list(roofs.values()))[0]
    crown = (x, w, top)
    row.solid(x, w, top)
    facade(rng, row, x, w, top, style)
    if roof == "parapet":
        row.shape(box(x - 0.12, top - 0.45, w + 0.24, 0.45))
    elif roof == "plant":
        pw = w * rng.uniform(0.25, 0.45)
        row.solid(x + (w - pw) * rng.choice([0.2, 0.5, 0.8]), pw, top + rng.uniform(0.6, 1.1), top - 0.1)
    elif roof == "side":
        pw = w * rng.uniform(0.35, 0.55)
        row.solid(x if rng.random() < 0.5 else x + w - pw, pw, top + rng.uniform(1, 2), top - 0.1)
    elif roof in ("setback", "deco"):
        cx, cw, ct = crown
        for _ in range(rng.choice([2, 3]) if roof == "deco" else 1):
            inset, rise = cw * (0.14 if roof == "deco" else 0.18), rng.uniform(1.1, 1.8)
            cx, cw = cx + inset, cw - 2 * inset
            row.solid(cx, cw, ct + rise, ct - 0.1)
            ct += rise
        crown = (cx, cw, ct)
    mid = crown[0] + crown[1] / 2
    if roof == "deco" or (tall and roof in ("flat", "setback") and rng.random() < 0.35):
        h = rng.uniform(2, 3.6)
        row.shape(poly([(mid - 0.3, crown[2] - 0.1), (mid - 0.08, crown[2] + h), (mid + 0.08, crown[2] + h), (mid + 0.3, crown[2] - 0.1)]))
    elif row.name == "front" and not tall and roof in ("flat", "parapet") and w > 3.4 and rng.random() < style["water_towers"]:
        water_tower(row, x + w * rng.choice([0.35, 0.5, 0.65]), top)


# ---------------------------------------------------------------- landmarks
# each takes the left edge x and returns nothing; its width is in LANDMARKS


def portal_crane(rng, row, x, style, flip=False):
    s = -1 if flip else 1
    c = x + 5.5
    q = 17.5
    row.solid(x, 11, q)
    for dx in (-2.2, 2.2):
        row.line((c + dx, q - 0.2), (c + dx * 0.5, q + 6), w=0.55)
    row.line((c - 1.9, q + 2.2), (c + 1.9, q + 2.2), w=0.35)
    row.shape(box(c - 2.1, q + 6, 4.2, 0.6), box(c - 1.7, q + 6.5, 3.4, 2.4))
    tip = (c + s * 8, q + 18.5)
    row.lattice((c + s * 0.8, q + 8.6), tip, 1.3, 0.4, 11)
    row.line((c - s * 1.2, q + 8.8), (c - s * 0.4, q + 12.4), (c + s * 4, q + 13.6), w=0.26)
    row.line(tip, (tip[0], q + 11), w=0.16)
    row.shape(box(tip[0] - 0.35, q + 10.3, 0.7, 0.8))


def gantry_crane(rng, row, x, style, flip=False):
    s = -1 if flip else 1
    c = x + 8
    q = 17
    row.solid(x, 16, q)
    for dx in (-2.6, 2.6):
        row.line((c + dx, q - 0.2), (c + dx, q + 13.5), w=0.6)
    row.line((c - 2.6, q + 4.6), (c + 2.6, q + 4.6), w=0.45)
    row.line((c - 2.6, q + 4.6), (c + 2.6, q + 9.8), w=0.28)
    row.shape(box(c - 7.6 if s > 0 else c - 11, q + 9.8, 18.6, 0.75))
    top = (c + s * 1.2, q + 18.5)
    row.line((c - 2.6, q + 13.4), top, (c + 2.6, q + 13.4), w=0.45)
    row.line((c - s * 7, q + 10.4), top, (c + s * 10.4, q + 10.4), w=0.22)
    row.line(top, (c + s * 6, q + 10.4), w=0.22)
    row.shape(box(c - s * 3 - 1.1, q + 10.5, 2.2, 1.3))
    row.line((c + s * 7, q + 9.8), (c + s * 7, q + 5.4), w=0.16)
    row.shape(box(c + s * 7 - 1.1, q + 4.5, 2.2, 0.95))


def tower_crane(rng, row, x, style, flip=False):
    s = -1 if flip else 1
    top = 23.0
    row.solid(x, 6.5, top)
    # bare columns and slabs of a building under construction
    for i in range(5):
        row.line((x + 0.2 + i * 1.52, top), (x + 0.2 + i * 1.52, top + 4.4), w=0.24)
    for i in range(1, 3):
        row.line((x, top + i * 2), (x + 6.5, top + i * 2), w=0.3)
    c = x + (1.4 if s > 0 else 5.1)
    row.lattice((c, top), (c, 41), 0.8, 0.8, 24, w=0.15)
    row.lattice((c - s * 4, 41), (c + s * 13, 41), 0.7, 0.5, 26, w=0.14)
    row.line((c - s * 3.8, 41.3), (c, 44), (c + s * 9, 41.3), w=0.16)
    row.line((c, 41), (c, 44), w=0.4)
    row.shape(box(c - s * 3.6 - 0.8, 39.6, 1.6, 1.4))
    row.line((c + s * 9.5, 41), (c + s * 9.5, 35.5), w=0.14)


def radio_mast(rng, row, x, style, flip=False):
    c = x + 3
    row.solid(x, 6, 19)
    row.lattice((c, 18.8), (c, 39), 3, 0.5, 15)
    row.line((c, 39), (c, 44.5), w=0.26)
    for y, dx in ((29, -1.2), (31.6, 1.1), (35, -0.8)):
        row.shape(disc(c + dx, y, 0.75))


def stacks(rng, row, x, style, flip=False):
    """A power station: hall and three chimneys."""
    row.solid(x, 15, 16.5)
    row.solid(x + 9.5, 5.5, 20.5)
    for i, h in enumerate((33.5, 34.5, 33.5)):
        cx = x + 2 + i * 2.9
        row.shape(poly([(cx - 0.85, 16), (cx - 0.55, h), (cx + 0.55, h), (cx + 0.85, 16)]), box(cx - 0.75, h - 0.5, 1.5, 0.5))
    facade(rng, row, x + 9.5, 5.5, 20.5, style | {"windows": {"piers": 1}})


def silos(rng, row, x, style, flip=False):
    row.solid(x, 4, 31)
    row.solid(x + 0.8, 2.2, 32.2, 30.9)
    for i in range(5):
        cx = x + 5.5 + i * 2.9
        row.solid(cx - 1.45, 2.9, 25)
        if i:
            row.panes.append((cx - 1.55, 0, 0.2, 24.6))
        row.shape(f"M{num(cx - 1.35)} {num(HEIGHT - 24.9)}a1.35 1.1 0 0 1 2.7 0z")
    row.shape(box(x + 3.9, 27, 15.2, 0.8))
    for i in range(5):
        row.line((x + 5.5 + i * 2.9, 25.5), (x + 5.5 + i * 2.9, 27.2), w=0.3)
    row.solid(x + 18.4, 1.8, 28.4)


def clock_tower(rng, row, x, style, flip=False):
    c = x + 2.1
    row.solid(x, 4.2, 31)
    row.shape(box(x - 0.35, 30.6, 4.9, 0.6), box(x - 0.25, 24.8, 4.7, 0.4), box(x + 0.4, 31, 3.4, 1.6))
    row.shape(poly([(x - 0.1, 32.5), (c, 39.5), (x + 4.3, 32.5)]))
    row.line((c, 39), (c, 41.5), w=0.2)
    color = LIGHT["front"][0]
    row.lights.append((color, disc(c, 27.9, 1.45)))
    row.strokes_over = getattr(row, "strokes_over", []) + [((c, 27.9), (c, 29)), ((c, 27.9), (c + 0.75, 27.5))]


def church(rng, row, x, style, flip=False):
    row.solid(x + 3, 8, 19)
    row.shape(poly([(x + 3, 18.9), (x + 5, 22.6), (x + 9, 22.6), (x + 11, 18.9)]))
    row.solid(x, 3.2, 25)
    row.shape(poly([(x - 0.15, 24.9), (x + 1.6, 36.5), (x + 3.35, 24.9)]))
    row.line((x + 1.6, 36), (x + 1.6, 38.2), w=0.18)
    row.line((x + 1.1, 37.5), (x + 2.1, 37.5), w=0.18)


def dome(rng, row, x, style, flip=False):
    c = x + 6.5
    row.solid(x, 13, 20)
    row.shape(box(x - 0.2, 19.6, 13.4, 0.5))
    facade(rng, row, x, 13, 19.6, style | {"windows": {"piers": 1}})
    row.solid(c - 3.4, 6.8, 22)
    for i in range(8):
        row.line((c - 2.8 + i * 0.8, 21.8), (c - 2.8 + i * 0.8, 24.6), w=0.4)
    row.shape(box(c - 3.2, 24.4, 6.4, 0.6))
    row.shape(f"M{num(c - 2.9)} {num(HEIGHT - 24.9)}c0 -3.4 1.5 -5 2.9 -5.4c1.4 0.4 2.9 2 2.9 5.4z", box(c - 0.6, 30, 1.2, 1.5))
    row.shape(poly([(c - 0.7, 31.4), (c, 34.6), (c + 0.7, 31.4)]))


def wheel(rng, row, x, style, flip=False):
    c, y, r = x + 8.2, 28.5, 7.6
    row.solid(x, 16.4, 17)
    circle = lambda rr, w: row.strokes.append((w, disc(c, y, rr)))
    circle(r, 0.34)
    circle(r - 0.9, 0.18)
    for i in range(16):
        a = math.pi * i / 8
        row.line((c, y), (c + r * math.cos(a), y + r * math.sin(a)), w=0.13)
        row.shape(box(c + r * math.cos(a) - 0.42, y + r * math.sin(a) - 0.75, 0.84, 0.75))
    row.shape(disc(c, y, 0.7))
    row.line((c - 3.6, 16.8), (c, y), (c + 3.6, 16.8), w=0.5)


def bridge(rng, row, x, style, flip=False, span=92.0):
    """A suspension bridge over open water."""
    deck, head = 22.0, 41.0
    a, b = x + span * 0.22, x + span * 0.78
    row.shape(box(x - 4, deck, span + 8, 0.7))
    row.line((x - 4, deck - 0.9), (x + span + 4, deck - 0.9), w=0.2)
    row.line(*[(x - 4 + i * 1.5, deck - (0.9 if i % 2 else 0)) for i in range(int((span + 8) / 1.5) + 1)], w=0.15)
    for t in (a, b):
        for dx in (-1.0, 1.0):
            row.shape(box(t + dx - 0.35, 0, 0.7, head))
        for y in (25.5, 31, 36, head - 0.8):
            row.shape(box(t - 1.3, y, 2.6, 0.6))
        row.shape(box(t - 2, 0, 4, 17.8))

    def cable(u):
        if u < a:
            return deck + 0.8 + (head - deck - 0.8) * ((u - x + 4) / (a - x + 4)) ** 1.6
        if u > b:
            return deck + 0.8 + (head - deck - 0.8) * ((x + span + 4 - u) / (x + span + 4 - b)) ** 1.6
        m = (a + b) / 2
        return deck + 2 + (head - deck - 2) * ((u - m) / (b - m)) ** 2

    pts = [x - 4 + i * (span + 8) / 120 for i in range(121)]
    row.line(*[(u, cable(u)) for u in sorted(pts + [a, b])], w=0.32)
    u = x
    while u < x + span:
        if min(abs(u - a), abs(u - b)) > 1.2 and cable(u) > deck + 1:
            row.line((u, deck), (u, cable(u)), w=0.12)
        u += 1.7


def wreck(rng, row, x, style, flip=False):
    """A freighter lying on its side in the bay."""
    tilt = math.radians(7)
    r = lambda px, py: (x + px * math.cos(tilt) - py * math.sin(tilt), 15.2 + px * math.sin(tilt) * 0.75 + py * math.cos(tilt))
    row.shape(poly([r(0, -3), r(-0.6, 3.2), r(5.6, 3.2), r(5.6, 2.4), r(21, 2.4), r(21.6, 3.8), r(25.6, 4.2), r(22.6, -4.5)]))
    row.shape(poly([r(0.8, 3), r(0.8, 7.2), r(4.6, 7.2), r(5, 3)]), poly([r(0.3, 6.9), r(0.3, 7.5), r(5, 7.5), r(5, 6.9)]), poly([r(1.6, 7.3), r(1.5, 9.6), r(3, 9.6), r(3.2, 7.3)]))
    row.line(r(11, 2.4), r(11, 10.5), w=0.34)
    row.line(r(17, 2.4), r(17, 9.5), w=0.34)
    row.line(r(11, 4), r(14.5, 8.6), w=0.22)
    row.line(r(17, 4), r(13.8, 7.6), w=0.22)
    row.line(r(4, 9.4), r(11, 10.4), r(17, 9.4), r(25, 4.3), w=0.12)


def water(rng, row, x, w):
    row.water.append((WATER, box(x, 0, w + 0.05, WATERLINE)))
    y = WATERLINE - 0.7
    while y > 0.4:
        u = x + rng.uniform(0, 5)
        while u < x + w - 1:
            length = min(rng.uniform(1.2, 6), x + w - u)
            color = rng.choices([RIPPLE, LIGHT["front"][0]], [12, 1])[0]
            row.water.append((color, box(u, y, length if color == RIPPLE else min(length, 1.4), 0.16)))
            u += length + rng.uniform(2, 9)
        y -= rng.uniform(0.8, 1.2)


def lighthouse(rng, row, x, style, flip=False):
    c = x + 3.5
    row.shape(poly([(x - 2, 15), (x + 0.5, 18.4), (x + 6.5, 18.6), (x + 9, 15)]))
    row.shape(poly([(c - 1.5, 18), (c - 0.95, 29), (c + 0.95, 29), (c + 1.5, 18)]), box(c - 1.5, 29, 3, 0.5), box(c - 0.8, 31.2, 1.6, 0.35))
    row.line((c - 0.7, 29.4), (c - 0.7, 31.3), w=0.2)
    row.line((c + 0.7, 29.4), (c + 0.7, 31.3), w=0.2)
    row.shape(poly([(c - 1, 31.4), (c, 33), (c + 1, 31.4)]))
    row.lights.append((LIGHT["front"][1], box(c - 0.5, 29.5, 1, 1.7)))


def rig(rng, row, x, style, flip=False):
    """The headquarters of the Protectorate: a converted oil rig in the bay."""
    for dx in (3, 7, 12, 16):
        row.shape(box(x + dx, 0, 0.9, 22))
    row.line((x + 3.4, 17), (x + 7.4, 21.5), (x + 12.4, 17), (x + 16.4, 21.5), w=0.2)
    row.shape(box(x + 1, 21.4, 18, 1.3), box(x + 3, 22.6, 5, 4.4), box(x + 8, 22.6, 4, 7.6), box(x + 12, 22.6, 5, 3.2))
    row.shape(poly([(x + 9.7, 30), (x + 9.9, 34), (x + 10.1, 34), (x + 10.3, 30)]))
    row.strokes.append((0.2, f"M{num(x - 1.5)} {num(HEIGHT - 21.6)}a11.5 14.6 0 0 1 23 0"))
    for i in range(6):
        for j in range(2):
            row.lights.append((LIGHT["mid"][0], x + 3.6 + i * 1.35 + (0.2 if i > 2 else 0), 23.6 + j * 1.5, 0.5, 0.55))


LANDMARKS = {
    "portal_crane": (portal_crane, 11), "gantry_crane": (gantry_crane, 16), "tower_crane": (tower_crane, 6.5), "radio_mast": (radio_mast, 6),
    "stacks": (stacks, 15), "silos": (silos, 20.2), "clock_tower": (clock_tower, 4.2), "church": (church, 11), "dome": (dome, 13),
    "wheel": (wheel, 16.4), "bridge": (bridge, 92), "wreck": (wreck, 25), "lighthouse": (lighthouse, 7), "rig": (rig, 20),
}

# ---------------------------------------------------------------- variants
# districts as (end, name); landmarks as (x, row, name[, flip]). The spines of
# volumes 1 to 6 lie at 191, 234, 270, 307, 348 and 385 to 426; the figure on the
# spine hides 426 to 505 there, but not on the boards.

CITY = [(48, "docks"), (120, "town"), (178, "downtown"), (252, "town"), (330, "downtown"), (395, "town"), (470, "downtown"), (560, "town"), (640, "downtown"), (700, "town")]
CITY_MARKS = [(22, "mid", "portal_crane"), (70, "front", "stacks"), (98, "mid", "church"), (160, "mid", "tower_crane"), (208, "mid", "radio_mast"), (246, "mid", "clock_tower"), (290, "mid", "tower_crane", True),
              (322, "mid", "dome"), (362, "mid", "church"), (397, "mid", "radio_mast"), (440, "mid", "clock_tower"), (500, "front", "stacks"), (530, "mid", "dome"), (585, "mid", "tower_crane"), (655, "mid", "portal_crane", True)]
HARBOUR = [(60, "town"), (105, "downtown"), (172, "town"), (296, "docks"), (398, "water"), (470, "town"), (545, "downtown"), (610, "docks"), (700, "town")]
HARBOUR_MARKS = [(40, "mid", "clock_tower"), (120, "mid", "church"), (148, "mid", "wheel"), (196, "mid", "gantry_crane"), (222, "mid", "gantry_crane"), (246, "mid", "silos"), (279, "mid", "portal_crane"), (272, "front", "stacks"),
                 (301, "mid", "bridge"), (340, "front", "wreck"), (386, "front", "lighthouse"), (418, "mid", "radio_mast"), (452, "mid", "dome"), (520, "mid", "tower_crane"), (553, "mid", "portal_crane", True), (575, "mid", "gantry_crane", True), (640, "mid", "radio_mast"), (668, "mid", "church")]
BAY = [(75, "downtown"), (150, "town"), (184, "docks"), (272, "water"), (322, "docks"), (440, "downtown"), (520, "town"), (600, "downtown"), (700, "town")]
BAY_MARKS = [(30, "mid", "tower_crane"), (95, "mid", "dome"), (128, "mid", "radio_mast"), (160, "mid", "gantry_crane"), (206, "mid", "rig"), (238, "front", "wreck"), (188, "front", "lighthouse"), (277, "mid", "silos"), (304, "mid", "portal_crane"),
             (330, "mid", "clock_tower"), (368, "mid", "tower_crane"), (404, "mid", "dome"), (455, "front", "stacks"), (480, "mid", "wheel"), (548, "mid", "clock_tower"), (610, "mid", "church"), (650, "mid", "radio_mast")]

GRID = {"grid": 6, "bands": 1.5, "piers": 1.5, "dark": 1.5}
BASE = {"windows": GRID, "lit": [0.08, 0.18, 0.18, 0.3, 0.45], "panes": True, "scale": 1.0, "deco": 0.3, "water_towers": 0.22, "w": {"far": (3, 8), "mid": (3, 8), "front": (3.4, 9)}, "haze": False}
SMALL = {"far": (2, 5.5), "mid": (2.2, 6), "front": (2.6, 7.2)}
VARIANTS = {
    "a-jetzige": BASE | {"seed": 8, "districts": CITY, "marks": [m for m in CITY_MARKS if m[2] in ("radio_mast", "tower_crane", "portal_crane", "church")], "windows": {"grid": 5, "few": 3, "dark": 2}, "panes": False, "scale": 0.82, "lit": [0.15, 0.3, 0.3, 0.5], "water_towers": 0.1, "w": SMALL},
    "b-wahrzeichen": BASE | {"seed": 4, "districts": CITY, "marks": CITY_MARKS},
    "c-hafen": BASE | {"seed": 9, "districts": HARBOUR, "marks": HARBOUR_MARKS},
    "f-scherenschnitt": BASE | {"seed": 5, "districts": BAY, "marks": BAY_MARKS, "windows": {"few": 4, "dark": 6}, "lit": [0.06, 0.12, 0.2], "panes": False, "scale": 1.15},
    "d-hochhaeuser": BASE | {"seed": 12, "districts": [(90, "downtown"), (140, "town"), (235, "downtown"), (262, "town"), (420, "downtown"), (455, "town"), (580, "downtown"), (620, "town"), (700, "downtown")],
                             "marks": [(55, "mid", "tower_crane"), (112, "mid", "dome"), (172, "mid", "clock_tower"), (246, "mid", "church"), (318, "mid", "tower_crane"), (376, "mid", "dome"), (436, "mid", "radio_mast"), (520, "mid", "tower_crane", True), (598, "mid", "clock_tower")],
                             "windows": {"piers": 4, "bands": 4, "grid": 2, "dark": 1}, "deco": 1.6, "water_towers": 0.1, "w": {"far": (3, 7), "mid": (3.5, 9), "front": (4, 11)}},
    "e-nebel": BASE | {"seed": 21, "districts": HARBOUR, "marks": HARBOUR_MARKS, "haze": True, "windows": {"grid": 3, "few": 3, "dark": 4}, "panes": False, "lit": [0.1, 0.2, 0.3], "w": {"far": (4, 10), "mid": (3.5, 9), "front": (4, 11)}},
}


def fill(rng, row, a, b, district, style):
    if b - a < 0.3:
        return
    low, tower, towers, gaps = DISTRICTS[district][row.name]
    lo, hi = style["w"][row.name]
    parts = []
    while sum(w for w, _ in parts) < b - a:
        if parts and parts[-1][1] and rng.random() < gaps:
            parts.append((rng.uniform(1.4, 3.6) * (1.6 if row.name == "far" else 1), False))
        else:
            parts.append((lo + (hi - lo) * rng.betavariate(1.5, 2.4), True))
    if len(parts) > 1 and sum(w for w, _ in parts) - (b - a) > parts[-1][0] / 2:
        parts.pop()
    k = (b - a) / sum(w for w, _ in parts)
    x, last = a, 0
    for w, built in parts:
        w *= k
        if built:
            tall = rng.random() < towers and w > 1.6
            span = tower if tall else low
            top = rng.uniform(*span)
            if abs(top - last) < 1:
                top += 1.6 if top < last + 0.5 and top + 1.6 < span[1] + 1 else -1.6
            building(rng, row, x, w, top, tall, style)
            last = top
        x += w


def draw(style):
    rng = random.Random(style["seed"])
    rows = []
    for name in ("far", "mid", "front"):
        row = Row(name)
        marks = sorted((m[0], m[2], len(m) > 3) for m in style["marks"] if m[1] == name)
        taken = [(x, x + LANDMARKS[n][1]) for x, n, _ in marks]
        start = 0.0
        for end, district in style["districts"]:
            if district == "water":
                if name == "front":
                    water(rng, row, start, end - start)
            else:
                x = start
                for a, b in taken:
                    if b <= x or a >= end:
                        continue
                    fill(rng, row, x, max(x, a), district, style)
                    x = b
                fill(rng, row, x, end, district, style)
            start = end
        for x, n, flip in marks:
            LANDMARKS[n][0](rng, row, x, style, flip)
        rows.append(row)
    return rows


def svg(style):
    rows = draw(style)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}mm" height="{HEIGHT}mm" viewBox="0 0 {num(WIDTH)} {num(HEIGHT)}">']
    if style["haze"]:
        out.append('<defs><linearGradient id="haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6e6e5" stop-opacity="0"/><stop offset="0.55" stop-color="#e6e6e5" stop-opacity="0.78"/></linearGradient></defs>')
    for i, row in enumerate(rows):
        hidden = [max(v) for v in zip(*(r.roof for r in rows[i + 1:]))] if i < 2 else None

        def clear(x, y, w):
            return hidden is None or max(hidden[int(x * 10) - 1:int((x + w) * 10) + 2], default=0) + 0.25 < y

        out += [f'<path fill="{color}" d="{d}"/>' for color, d in row.water]
        # one path each: in a common one, overlaps of opposite winding become holes
        out.append(f'<g fill="{FILL[row.name]}">' + "".join(f'<path d="{d}"/>' for d in row.fills) + "</g>")
        for w in sorted({w for w, _ in row.strokes}):
            out.append(f'<path fill="none" stroke="{FILL[row.name]}" stroke-width="{num(w)}" stroke-linejoin="round" d="{"".join(d for v, d in row.strokes if v == w)}"/>')
        panes = "".join(box(*p) for p in row.panes if p[3] > 5 or clear(p[0], p[1], p[2]))
        if panes:
            out.append(f'<path fill="{PANE[row.name]}" d="{panes}"/>')
        for color in sorted({l[0] for l in row.lights}):
            d = "".join(l[1] if len(l) == 2 else box(*l[1:]) for l in row.lights if l[0] == color and (len(l) == 2 or clear(*l[1:4])))
            out.append(f'<path fill="{color}" d="{d}"/>')
        for a, b in getattr(row, "strokes_over", []):
            out.append(f'<path stroke="{FILL["front"]}" stroke-width="0.26" d="M{num(a[0])} {num(HEIGHT - a[1])}L{num(b[0])} {num(HEIGHT - b[1])}"/>')
        if style["haze"] and i < 2:
            out.append(f'<rect x="0" y="{num(HEIGHT - 33 + 3 * i)}" width="{num(WIDTH)}" height="{num(33 - 3 * i)}" fill="url(#haze)"/>')
    return "\n".join(out + ["</svg>", ""])


if __name__ == "__main__":
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or VARIANTS:
        (target / f"skyline-{name}.svg").write_text(svg(VARIANTS[name]), encoding="utf-8")
        print(target / f"skyline-{name}.svg")
