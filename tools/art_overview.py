#!/usr/bin/env python3
"""Build out/art-overview/: a browsable page of the current cover art, all
alternatives and the known problems (thumbnails, effective dpi, cover renders).

  tools/art_overview.py            (needs built interiors for the spine widths)
"""

import json
import re
import shutil
import subprocess
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

ROOT = build.ROOT
ART = ROOT / "data" / "artwork"
OUT = ROOT / "out" / "art-overview"
THUMBS = OUT / "img"

SECTIONS = {
    "Used in kkzinho's print": "current",
    "Alternatives (extra)": "extra",
    "Spine (tall full-body figures for spines 6-8)": "spine",
    "Front (portrait covers)": "front",
    "Back (landscape scenes)": "back",
    "Textures and skylines": "texture",
}


def md_tables(path: Path, sections):
    """Yield (category, header, cells) for every table row under a known heading."""
    cat, header = None, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            cat = sections.get(line.lstrip("#").strip())
            header = None
        elif cat and line.startswith("|"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if header is None:
                header = [c.lower() for c in cells]
            elif not set(line) <= set("|-: "):
                yield cat, header, [c.replace("\\|", "|") for c in cells]


def plain(s: str) -> str:
    return re.sub(r"\*\*|`", "", s).strip()


def first_url(s: str) -> str:
    m = re.search(r"https?://[^\s)>,]+", s)
    return m.group(0) if m else ""


def image_size(path: Path):
    if path.suffix.lower() == ".svg":
        return None
    try:
        return build.image_size(path)
    except subprocess.CalledProcessError:
        return None


def collect():
    items = {}

    def add(path: Path, **kw):
        key = str(path.resolve())
        if key in items or not path.exists():
            return
        items[key] = {"path": str(path.resolve().relative_to(ROOT)), **kw}

    for cat, head, cells in md_tables(ART / "CREDITS.md", SECTIONS):
        row = dict(zip(head, cells))
        m = re.search(r"`([^`]+)`", row.get("file", ""))
        if not m or "*" in m.group(1):
            continue
        add(
            ART / m.group(1),
            cat=cat,
            artist=plain(row.get("artist") or row.get("author") or ""),
            title=plain(row.get("title", "")),
            source=first_url(row.get("source", "")),
            use=plain(row.get("used for") or row.get("suggested use") or ""),
            notes=plain(row.get("notes") or row.get("licence notes") or ""),
        )

    for _, head, cells in md_tables(ART / "textures" / "SOURCES.md", {"Image sources": "texture"}):
        row = dict(zip(head, cells))
        add(
            ART / "textures" / plain(row["file"]),
            cat="texture",
            artist=plain(row.get("author", "")),
            title=plain(row.get("description", "")),
            source=first_url(row.get("source page", "")),
            use="",
            notes=plain(row.get("license", "")),
        )

    for p in sorted((ART / "symbol").glob("*")):
        add(p, cat="texture", artist="", title="Worm-Symbol (nachgezeichnet)", source="", use="Rückseite, Arc-Seiten", notes="")

    for p in sorted((ROOT / "data").glob("*")):
        if p.suffix.lower() in (".jpg", ".jpeg", ".png"):
            add(p, cat="older", artist="", title=p.stem, source="", use="", notes="ältere Sammlung in data/")
    return list(items.values())


def target_boxes(printer, design):
    panel_w = printer["trim-width"] + printer.get("board-extra-width", 0.0)
    panel_h = printer["trim-height"] + printer.get("board-extra-height", 0.0)
    fr, bk = design["front"], design["back"]
    return {
        "front": (panel_w - 2 * fr["art-inset-x"], panel_h - fr["art-inset-top"] - fr["art-inset-bottom"]),
        "back": (panel_w - 2 * bk["art-inset-x"], bk["art-height"]),
    }


def dpi(size, box, zoom=1.0):
    if not size:
        return None
    w, h = size
    return round(25.4 / (max(box[0] / w, box[1] / h) * zoom))


def run(args):
    subprocess.run(args, check=True)


def thumb(src: Path, dst: Path, width=520):
    if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime:
        return
    vf = f"scale='min({width},iw)':-2"
    if src.suffix.lower() == ".svg":
        run(["ffmpeg", "-loglevel", "error", "-y", "-width", str(width * 2), "-i", str(src), "-vf", vf, "-q:v", "80", str(dst)])
    else:
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-vf", vf, "-frames:v", "1", "-q:v", "80", str(dst)])


def main():
    cfg, printer = build.load_cfg()
    with open(ROOT / "cover.toml", "rb") as f:
        design = tomllib.load(f)
    boxes = target_boxes(printer, design)
    if OUT.exists():
        shutil.rmtree(OUT / "covers", ignore_errors=True)
    THUMBS.mkdir(parents=True, exist_ok=True)
    (OUT / "covers").mkdir(exist_ok=True)

    items = collect()
    jobs = []
    for i, it in enumerate(items):
        src = ROOT / it["path"]
        it["id"] = f"a{i:03d}"
        size = image_size(src)
        it["size"] = list(size) if size else None
        it["dpiFront"] = dpi(size, boxes["front"])
        it["dpiBack"] = dpi(size, boxes["back"])
        it["thumb"] = f"img/{it['id']}.webp"
        jobs.append((src, THUMBS / f"{it['id']}.webp"))

    by_path = {it["path"]: it for it in items}
    volumes = []
    for v in cfg["volume"]:
        entry = {"number": v["number"], "title": v["title"], "arcs": v["arcs"], "credits": v["art-credits"]}
        for side in ("front", "back"):
            path = v.get(f"{side}-art", "")
            it = by_path.get(path)
            entry[side] = {
                "path": path,
                "id": it["id"] if it else None,
                "dpi": dpi(it["size"], boxes[side], v.get(f"{side}-zoom", 1.0)) if it and it["size"] else None,
            }
        volumes.append(entry)
    spine_char = by_path.get(design["panorama"].get("character", ""))

    refs = sorted((ROOT / "data" / "reference" / "kkzinho").glob("*.jpeg"))
    for r in refs:
        jobs.append((r, THUMBS / f"ref-{r.stem}.webp"))

    jobs.append((ART / "textures" / "texture-grey-watercolor-02-pexels.jpg", THUMBS / "paper.webp", 1400))
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda j: thumb(*j), jobs))
        list(ex.map(lambda j: thumb(*j, width=1100), [(r, THUMBS / f"refl-{r.stem}.webp") for r in refs]))

    # cover renders and spine panorama
    pages = build.volume_pages([v["number"] for v in cfg["volume"]])
    widths = {v: round(build.spine_width(printer, p), 3) for v, p in pages.items()}
    spines = json.dumps({str(k): w for k, w in widths.items()})

    def cover(n):
        png = OUT / "covers" / f"cover-{n}.png"
        build.typst("template/cover.typ", png, {"volume": n, "spines": spines}, extra=["--ppi", "90"])
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "82", str(png.with_suffix(".webp"))])
        png.unlink()

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(cover, [v["number"] for v in cfg["volume"]]))
    build.spines_preview(cfg, printer, pages)
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(build.OUT / "spines-preview.png"), "-q:v", "85", str(OUT / "covers" / "spines.webp")])

    data = {
        "printer": printer["name"],
        "boxes": {k: [round(x, 1) for x in v] for k, v in boxes.items()},
        "volumes": volumes,
        "spine": {"id": spine_char["id"] if spine_char else None, "path": design["panorama"].get("character", "")},
        "pages": pages,
        "spineWidths": widths,
        "items": items,
        "refs": [r.stem for r in refs],
    }
    (OUT / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copy(ROOT / "tools" / "art_overview.html", OUT / "index.html")
    print(OUT / "index.html", f"({len(items)} images)")


if __name__ == "__main__":
    main()
