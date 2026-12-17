# Lulu projects

One project per volume at <https://www.lulu.com/account/projects>, goal "Print Your Book"
(not for sale). Open one with *Revise*.

| Book | Project ID | Pages | Spine    | Cover (mm)      | Print cost |
|------|------------|-------|----------|-----------------|------------|
| I    | `yv4g8qd`  | 616   | 42.88 mm | 392.13 × 273.05 | 20.89 EUR  |
| II   | `45z8qwy`  | 522   | 36.53 mm | 385.78 × 273.05 | 19.07 EUR  |
| III  | `w4n7rdg`  | 504   | 36.53 mm | 385.78 × 273.05 | 18.73 EUR  |
| IV   | `gjed27v`  | 598   | 41.28 mm | 390.52 × 273.05 | 20.54 EUR  |
| V    | `w4n7rmg`  | 508   | 36.53 mm | 385.78 × 273.05 | 18.80 EUR  |
| VI   | `p6z57vq`  | 598   | 41.28 mm | 390.52 × 273.05 | 20.54 EUR  |
| VII  | `w4n7rpg`  | 526   | 36.53 mm | 385.78 × 273.05 | 19.15 EUR  |
| VIII | `7k28e7m`  | 644   | 44.45 mm | 393.70 × 273.05 | 21.43 EUR  |

Spine, cover size and cost are Lulu's figures (December 2026, 159.15 EUR in total, without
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

*Review* ends with a button "Confirm and Publish", also for print-only projects. Nothing is
ordered before that.

## Margins

Lulu recommends more than the profile in `printers.toml` has:

| What                      | Lulu                                   | Profile              |
|---------------------------|----------------------------------------|----------------------|
| inside margin             | 29 mm (400–600 pages), 32 mm (> 600)   | 27 mm                |
| running header            | 12.7 mm from the edge                  | about 8 mm           |
| page number               | 12.7 mm from the edge                  | about 11 mm          |

Lulu accepts the files without a warning. A wider inside margin adds pages and can change
the spine width, so every volume needs both files uploaded again.
