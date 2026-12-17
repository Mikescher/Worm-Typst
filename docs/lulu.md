# Lulu projects

One project per volume at <https://www.lulu.com/account/projects>, goal "Print Your Book"
(not for sale). All eight are published (status *Complete*, *Private Access*): only this account
can order them, from *My Projects*; the bookstore does not list them. Open one with *Revise*.

| Book | Project ID | Pages | Spine    | Cover (mm)      | Print cost |
|------|------------|-------|----------|-----------------|------------|
| I    | `yv4g8qd`  | 646   | 44.45 mm | 393.70 × 273.05 | 21.47 EUR  |
| II   | `45z8qwy`  | 544   | 38.10 mm | 387.35 × 273.05 | 19.50 EUR  |
| III  | `w4n7rdg`  | 522   | 36.53 mm | 385.78 × 273.05 | 19.07 EUR  |
| IV   | `gjed27v`  | 632   | 42.88 mm | 392.13 × 273.05 | 21.20 EUR  |
| V    | `w4n7rmg`  | 530   | 38.10 mm | 387.35 × 273.05 | 19.23 EUR  |
| VI   | `p6z57vq`  | 630   | 42.88 mm | 392.13 × 273.05 | 21.16 EUR  |
| VII  | `w4n7rpg`  | 544   | 38.10 mm | 387.35 × 273.05 | 19.50 EUR  |
| VIII | `7k28e7m`  | 666   | 44.45 mm | 393.70 × 273.05 | 21.85 EUR  |

Spine, cover size and cost are Lulu's figures (December 2026, 162.98 EUR in total, without
shipping).

Settings, the same for all: language English, category Fiction, US Trade 6×9 in, Standard
Black & White, 60# Cream — Uncoated, Hardcover Case Wrap, Matte, own cover uploaded.

## Uploading a changed volume

1. `tools/build.py all N`, then `tools/build.py pages` for the page count and spine width.
2. Open the project, go to *Design*.
3. If the interior changed: replace `out/worm-N-interior.pdf` **first**. This resets ink,
   paper, binding and finish, so select them again. The cover needs replacing only if it
   changed or the spine width did.
4. Replace `out/worm-N-cover.pdf` and compare its size with the one Lulu shows.
5. Wait for the preview: fold lines on the spine edges, text outside the shaded margin.
6. *Review*, then "Confirm and Publish": the change counts only from then on. Orders
   already placed keep the version they were placed with.

*Print-Ready Files* on the design and review pages downloads the files exactly as Lulu prints
them.

The notice about a missing full bleed on the interior can be ignored: nothing on the pages
reaches the edge.

## Margins

Lulu recommends more than the profile in `printers.toml` has for the headers:

| What                      | Lulu                                   | Profile                       |
|---------------------------|----------------------------------------|-------------------------------|
| inside margin             | 29 mm (400–600 pages), 32 mm (> 600)   | the same, see `inside-margin` |
| running header            | 12.7 mm from the edge                  | about 8 mm                    |
| page number               | 12.7 mm from the edge                  | about 11 mm                   |

Volumes over 600 pages set `inside-margin = 32.0` in `book.toml`; `tools/build.py interior`
warns when a volume's page count needs more than it has. A change of the inside margin
changes page counts and can change spine widths, which moves the spine panorama on every
cover: then all interiors and covers need uploading again.
