Worm (Typst)
============

A print version of [Worm](https://parahumans.wordpress.com/) by John C. "Wildbow" McCrae
in eight hardcover volumes, typeset with [Typst](https://typst.app/). Layout and cover
design follow [kkzinho's fan print](data/reference/kkzinho/README.md).

For personal use only – not for sale or distribution.

## Layout

| Path                     | Content                                                          |
|--------------------------|------------------------------------------------------------------|
| `html/`                  | one HTML file per chapter (source of the text)                   |
| `raw/`                   | the original EPUB/HTML/XML the chapter files were split from     |
| `content/chapters/`      | chapter text as Typst, generated from `html/`                    |
| `content/structure.json` | arcs and chapters, generated from `html/`                        |
| `content/epigraphs.toml` | quote on each arc's title page                                   |
| `content/cast.toml`      | cast list, each character with the arc of the first appearance   |
| `book.toml`              | book metadata, layout options, volume split and cover art        |
| `cover.toml`             | cover design parameters (fonts, sizes, positions)                |
| `printers.toml`          | trim size, margins, bleed and spine width per print service      |
| `template/`              | Typst templates: `interior.typ`, `cover.typ`, `markup.typ`       |
| `tools/`                 | converter, build, decision page and picture generator            |
| `fonts/`                 | fonts used (all SIL OFL)                                         |
| `data/`                  | artwork, textures and reference material; unused pictures stay   |
| `options/`               | blurbs and epigraphs to choose from, shown on the decision page  |
| `docs/`                  | print service research, Lulu projects, decision page             |

## Build

Needs `typst` (≥ 0.14, for the decision page 0.15) and Python ≥ 3.11.

~~~
tools/build.py interior        # out/worm-N-interior.pdf for all volumes
tools/build.py cover           # out/worm-N-cover.pdf (needs all interiors for the spine widths)
tools/build.py all 3           # interior and cover of volume 3
tools/build.py pages           # page counts and spine widths
tools/build.py spines          # out/spines-preview.png, all spines side by side
tools/build.py check           # effective dpi of the cover art
~~~

`tools/build.py convert` regenerates `content/` from `html/` and overwrites manual
edits there – fix typos in `content/chapters/` only once the converter is final.
Misdirected quotes are turned by the converter; single slips of the original go into
`CORRECTIONS` in `tools/html2typ.py`.

To check the cover geometry, render it with guide lines:

~~~
typst compile --root . --font-path fonts --input volume=1 --input guides=true \
  --input spines='{"1":40.5,"2":35.4,...}' template/cover.typ cover.png
~~~

## Cast list

Each volume ends with the characters who have appeared so far, taken from Wildbow's
[spoiler-free cast page](https://parahumans.wordpress.com/cast-spoiler-free/); `cast` in
`book.toml` turns it off. The page stops around arc 20 and leaves out a few characters
(Legend, Trickster, the Siberian), so volumes V to VIII have the same list.

## Decision page

`docs/art-overview/index.html` shows every cover picture, emblem, blurb, epigraph,
divider and spine figure that can be chosen, with the current state of the books
preselected, and the front matter and closing pages. Open it in a browser; it needs no server and no network.
`tools/art_overview.py` regenerates it, and also writes a version for hosting to
`out/art-overview/`.

## Artwork

`book.toml` sets the pictures, emblem and blurb of each volume, `cover.toml` the spine
figure and all positions. Sources are listed in `data/artwork/CREDITS.md`.
The subject of a front picture reaches over the frame where `front-cutout`, a black and
white mask of the same size, is white. A new front picture needs a new mask (made with
[rembg](https://github.com/danielgatis/rembg), model `birefnet-general`) or none at all.
`tools/make_skyline.py` draws the variants of the skyline; `skyline` in `cover.toml` picks one.
`tools/generate_art.py` buys new pictures from the OpenAI image API (about 30 USD per
million output tokens) and reads the key from `OPENAI_API_KEY` or the git-ignored
`out/openai.key`.

## Volumes

| Book | Arcs  | Title      |
|------|-------|------------|
| I    | 1–7   | Gestation  |
| II   | 8–11  | Parasite   |
| III  | 12–14 | Plague     |
| IV   | 15–17 | Migration  |
| V    | 18–20 | Chrysalis  |
| VI   | 21–24 | Cell       |
| VII  | 25–27 | Extinction |
| VIII | 28–31 | Teneral    |

## Printing

See [docs/printing-research.md](docs/printing-research.md) for the comparison of Lulu,
epubli and others, and [docs/lulu.md](docs/lulu.md) for the Lulu projects, their settings
and how to upload a changed volume. The profile in `book.toml` (`layout.printer`) selects trim size,
margins and cover geometry from `printers.toml`:

| Profile                     | Trim         | Cover upload | Spine                       |
|-----------------------------|--------------|--------------|-----------------------------|
| `lulu-casewrap-us-trade`    | 6×9 in       | PDF          | 1/16 in step table          |
| `lulu-casewrap-a5`          | A5           | PDF          | 1/16 in step table          |
| `epubli-hardcover-a5`       | A5           | JPG, 300 dpi | 0.0585 mm/page + 4 mm       |
| `epubli-hardcover-sachbuch` | 13.5×20.5 cm | JPG, 300 dpi | 0.0585 mm/page + 4 mm       |

Lulu's cover-template service returns the exact cover size for a page count, e.g.
`https://api.lulu.com/cover/api/v1/template/?binding_type=CW&mode=full&interior_width=6&interior_height=9&num_pages=616&pages_per_inch=444&target=print&theme=lulu2`
– compare its MediaBox with `out/worm-N-cover.pdf` before ordering.
