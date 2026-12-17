#!/usr/bin/env python3
"""Join skyline strips into the panorama that runs around the covers.

  tools/join_skyline.py OUT.webp STRIP...

The strips stand side by side on their bottom edge. Each one is cut near its
ends where the cut misses the windows, so that it looks like the wall of a
house. Needs Pillow and numpy.
"""

import sys

import numpy as np
from PIL import Image

SEARCH = 170  # px at each end in which the cut may lie


def load(path):
    a = np.array(Image.open(path).convert("RGBA")).astype(float)
    # the generated skies are not quite empty
    a[..., 3] = np.clip((a[..., 3] - 70) / (235 - 70), 0, 1) * 255
    a[a[..., 3] == 0] = 0
    return a


def cut_cost(a):
    """Per column: pixels that are neither plain front row nor plain back row."""
    solid = a[..., 3] > 200
    light = a[..., :3].mean(axis=2)
    front = solid & (light < 45)
    first = np.where(front.any(axis=0), front.argmax(axis=0), a.shape[0])
    below = np.arange(a.shape[0])[:, None] >= first[None, :]
    windows = (solid & below & ~front) | (solid & ~below & (np.abs(light - 98) > 22))
    cost = windows.sum(axis=0).astype(float)
    return np.convolve(cost, np.ones(9) / 9, mode="same")


def cut(a):
    cost = cut_cost(a)
    n = len(cost)
    left = 6 + int(np.argmin(cost[6:SEARCH] + np.arange(SEARCH - 6) * 0.02))
    right = n - 6 - int(np.argmin(cost[::-1][6:SEARCH] + np.arange(SEARCH - 6) * 0.02))
    print(f"cut {left}..{right} of {n}, cost {cost[left]:.1f} {cost[right - 1]:.1f}")
    return a[:, left:right]


def main():
    out, *paths = sys.argv[1:]
    joined = np.concatenate([cut(load(p)) for p in paths], axis=1)
    top = int((joined[..., 3] > 0).any(axis=1).argmax())
    im = Image.fromarray(joined[top:].round().astype("uint8"), "RGBA")
    im.save(out, lossless=True, exact=False)
    print(out, im.size)


if __name__ == "__main__":
    main()
