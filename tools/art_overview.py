#!/usr/bin/env python3
"""Build out/art-overview/: a browsable page of every open design decision
(cover art, emblems, blurbs, epigraphs, dividers), the current state and all
collected images.

Images are bundled as data URIs into packs/*.json, which keeps the number of
files to publish small. docs/art-overview/ gets the same page with plain image
files; it runs without a server or network: open its index.html in a browser.

  tools/art_overview.py            (needs built interiors for the spine widths)
"""

import base64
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
LOCAL = ROOT / "docs" / "art-overview"
CACHE = build.OUT / "art-overview-cache"
THUMBS = CACHE / "img"
PACK_LIMIT = 2_500_000  # bytes of image data per pack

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
        if key in items or not path.is_file():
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
    fr, bk = design["front"], design["back"]
    return {
        "front": (panel_w - 2 * fr["art-inset-x"], fr["art-height"]),
        "back": (panel_w - 2 * bk["art-inset-x"], bk["art-height"]),
    }


def dpi(size, box, zoom=1.0):
    if not size:
        return None
    w, h = size
    return round(25.4 / (max(box[0] / w, box[1] / h) * zoom))


def visible_focus(size, box, v, side):
    """Focus of the crop including front-shift, which moves the picture in mm."""
    focus = v.get(f"{side}-focus", [0.5, 0.0 if side == "front" else 0.5])
    shift = v.get(f"{side}-shift", [0, 0])
    scale = max(box[0] / size[0], box[1] / size[1]) * v.get(f"{side}-zoom", 1.0)
    extra = [size[i] * scale - box[i] for i in (0, 1)]
    return [round(min(1, max(0, focus[i] - shift[i] / extra[i])), 3) if extra[i] > 0.1 else focus[i] for i in (0, 1)]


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


def read_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def resolve(base: Path, name: str) -> Path:
    """Index files name their images relative to the repository or to themselves."""
    return next((p for p in (ROOT / name, base / name) if p.exists()), ROOT / name)


def collect_options():
    generated = read_json(ART / "generated" / "index.json", [])
    for g in generated:
        g["path"] = str(resolve(ART / "generated", g["file"]).relative_to(ROOT))
    symbols = read_json(ART / "symbol" / "volumes" / "index.json", [])
    for s in symbols:
        s["path"] = str(resolve(ART / "symbol" / "volumes", s["file"]).relative_to(ROOT))
    spines = read_json(ART / "generated" / "spine" / "index.json", [])
    for s in spines:
        s["path"] = str(resolve(ART / "generated", s["file"]).relative_to(ROOT))
    dividers = read_json(ART / "divider" / "index.json", [])
    for d in dividers:
        d["path"] = str(resolve(ART / "divider", d["file"]).relative_to(ROOT))
    epigraphs = {}
    for p in sorted((ROOT / "options").glob("epigraphs-*.json")):
        epigraphs |= read_json(p, {})
    return {
        "generated": generated,
        "symbols": symbols,
        "dividers": dividers,
        "spines": spines,
        "blurbs": read_json(ROOT / "options" / "blurbs.json", {"official": [], "volumes": {}}),
        "epigraphs": epigraphs,
        "upscaled": [
            {"path": str(p.relative_to(ROOT)), "size": list(build.image_size(p))}
            for p in sorted((ART / "upscaled").glob("*.*"))
            if p.suffix.lower() in (".jpg", ".png")
        ],
        "compare": [str(p.relative_to(ROOT)) for p in sorted((ART / "upscaled" / "compare").glob("*.*"))],
    }


def write_packs(files):
    """files: key -> image path. Returns the pack names in load order."""
    shutil.rmtree(OUT / "packs", ignore_errors=True)
    (OUT / "packs").mkdir(parents=True)
    names, pack, size = [], {}, 0

    def flush():
        nonlocal pack, size
        if pack:
            names.append(f"packs/p{len(names):02d}.json")
            (OUT / names[-1]).write_text(json.dumps(pack, indent=0), encoding="utf-8")
        pack, size = {}, 0

    for key, path in files.items():
        raw = path.read_bytes()
        mime = {".svg": "image/svg+xml", ".webp": "image/webp", ".png": "image/png"}[path.suffix]
        if size + len(raw) > PACK_LIMIT:
            flush()
        pack[key] = f"data:{mime};base64," + base64.b64encode(raw).decode()
        size += len(raw)
    flush()
    return names


FONT_LINKS = re.compile(r'<link rel="preconnect".*?rel="stylesheet"[^>]*>\n', re.S)


def write_local(data, files):
    shutil.rmtree(LOCAL / "img", ignore_errors=True)
    (LOCAL / "img").mkdir(parents=True)
    images = {}
    for key, path in files.items():
        name = re.sub(r"[^\w.-]+", "_", key.removeprefix("data/"))
        name = name if name.endswith(path.suffix) else name + path.suffix
        assert f"img/{name}" not in images.values(), name
        shutil.copy(path, LOCAL / "img" / name)
        images[key] = f"img/{name}"
    local = {k: v for k, v in data.items() if k != "packs"} | {"packs": [], "images": images}
    (LOCAL / "data.js").write_text("window.DATA = " + json.dumps(local, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    html = (ROOT / "tools" / "art_overview.html").read_text(encoding="utf-8")
    html, n = FONT_LINKS.subn('<link rel="stylesheet" href="fonts/fonts.css">\n<script src="data.js"></script>\n', html)
    assert n == 1
    (LOCAL / "index.html").write_text(html, encoding="utf-8")


def main():
    cfg, printer = build.load_cfg()
    with open(ROOT / "cover.toml", "rb") as f:
        design = tomllib.load(f)
    structure = read_json(ROOT / "content" / "structure.json", {})
    with open(ROOT / "content" / "epigraphs.toml", "rb") as f:
        epigraphs = tomllib.load(f)
    boxes = target_boxes(printer, design)
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    THUMBS.mkdir(parents=True, exist_ok=True)

    options = collect_options()
    files, jobs = {}, []

    def image(path: str, width=520) -> str:
        """Register an image for the packs and return its key."""
        src = ROOT / path
        key = path
        if key not in files:
            if src.suffix == ".svg" and src.stat().st_size < 60_000:
                files[key] = src
            else:
                dst = THUMBS / f"{path.replace('/', '__')}-{width}.webp"
                files[key] = dst
                jobs.append((src, dst, width))
        return key

    pages = build.volume_pages([v["number"] for v in cfg["volume"]])
    widths = {v: round(build.spine_width(printer, p), 3) for v, p in pages.items()}
    spines = json.dumps({str(k): w for k, w in widths.items()})

    covers = CACHE / "covers"
    covers.mkdir(exist_ok=True)

    def cover(n):
        png = covers / f"current-{n}.png"
        inputs = {"volume": n, "spines": spines}
        build.typst("template/cover.typ", png, inputs, extra=["--ppi", "110"])
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "82", str(png.with_suffix(".webp"))])
        png.unlink()

    current = design["panorama"]["character"]
    figures = [{"path": current, "title": "Jetzige Figur", "note": "Von sgcassidy."}]
    figures += [s for s in options["spines"] if s["path"] != current]

    def spine_row(job):
        i, figure = job
        png = covers / f"spines-{i}.png"
        build.spines_preview(cfg, printer, pages, panorama={"character": figure["path"]}, out=png)
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "85", str(png.with_suffix(".webp"))])
        png.unlink()

    skyline = design["panorama"]["skyline"]
    folder = ART / "textures" / "skyline-variants"
    skylines = [v | {"path": str((folder / v["file"]).resolve().relative_to(ROOT))} for v in read_json(folder / "index.json", [])]
    skylines.sort(key=lambda v: v["path"] != skyline)  # the page marks the first one as the current one

    def skyline_row(job):
        i, v = job
        png = covers / f"skyline-spines-{i}.png"
        build.spines_preview(cfg, printer, pages, ppi=130, panorama={"skyline": v["path"]}, out=png)
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-vf", "crop=iw:ih*0.36:0:ih*0.64", "-q:v", "85", str(png.with_suffix(".webp"))])
        png.unlink()
        png = covers / f"skyline-cover-{i}.png"
        build.typst("template/cover.typ", png, {"volume": 4, "spines": spines, "panorama": json.dumps({"skyline": v["path"]})}, extra=["--ppi", "110"])
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "82", str(png.with_suffix(".webp"))])
        png.unlink()

    def closing_start(n):
        out = subprocess.run(
            ["typst", "eval", "query(<closing-start>).first().location().page()", "--in", str(ROOT / "template/interior.typ"),
             "--root", str(ROOT), "--font-path", str(ROOT / "fonts"), "--ignore-system-fonts", "--input", f"volume={n}"],
            check=True, capture_output=True, text=True).stdout
        return int(out)

    # the pages around the text: front matter and closing pages
    matter = {3: f"1-7,{closing_start(3)}-{pages[3]}", 8: f"{closing_start(8)}-{pages[8]}"}

    def matter_pages(n):
        for old in covers.glob(f"page-{n}-*"):
            old.unlink()
        build.typst("template/interior.typ", covers / f"page-{n}-{{p}}.png", {"volume": n}, extra=["--ppi", "90", "--pages", matter[n]])
        for png in covers.glob(f"page-{n}-*.png"):
            run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "85", str(png.with_suffix(".webp"))])
            png.unlink()

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(cover, pages))
        list(ex.map(matter_pages, matter))
        list(ex.map(spine_row, enumerate(figures)))
        list(ex.map(skyline_row, enumerate(skylines)))
    for n in pages:
        files[f"cover-current-{n}"] = covers / f"current-{n}.webp"
        # covers of an earlier state, put there by hand for a comparison
        if (CACHE / "before" / f"current-{n}.webp").exists():
            files[f"cover-before-{n}"] = CACHE / "before" / f"current-{n}.webp"
    for n in matter:
        for p in covers.glob(f"page-{n}-*.webp"):
            files[p.stem] = p
    for i, figure in enumerate(figures):
        figure["img"] = f"spines-{i}"
        files[figure["img"]] = covers / f"spines-{i}.webp"

    for i, v in enumerate(skylines):
        v["img"] = image(v["path"], 5200)
        for kind in ("spines", "cover"):
            v[kind] = f"skyline-{kind}-{i}"
            files[v[kind]] = covers / f"skyline-{kind}-{i}.webp"

    def option(path, size=None, width=800, **kw):
        size = size or image_size(ROOT / path)
        return {"path": path, "img": image(path, width), "size": list(size) if size else None, **kw}

    generated = [
        option(g["path"], volume=g["volume"], side=g["side"], title=g["title"], note=g["motif"], variant=bool(g.get("variant")))
        for g in options["generated"]
    ]
    upscaled = [option(u["path"], size=u["size"]) for u in options["upscaled"]]
    for o in generated + upscaled:
        o["dpi"] = {side: dpi(o["size"], boxes[side]) for side in boxes}

    items = collect()
    for i, it in enumerate(items):
        size = image_size(ROOT / it["path"])
        it["id"] = f"a{i:03d}"
        it["size"] = list(size) if size else None
        it["dpiFront"] = dpi(size, boxes["front"])
        it["dpiBack"] = dpi(size, boxes["back"])
        it["thumb"] = image(it["path"], 520)

    volumes = []
    for v in cfg["volume"]:
        entry = {k: v[k] for k in ("number", "title", "arcs")}
        for side in ("front", "back"):
            path = v.get(f"{side}-art", "")
            size = image_size(ROOT / path)
            entry[side] = {
                "path": path,
                "img": image(path, 800),
                "size": size,
                "dpi": dpi(size, boxes[side], v.get(f"{side}-zoom", 1.0)),
                "zoom": v.get(f"{side}-zoom", 1.0),
                "focus": visible_focus(size, boxes[side], v, side),
            }
        entry["symbol"] = v.get("symbol", cfg["book"]["symbol"])
        image(entry["symbol"])
        entry["blurb"] = v.get("blurb")
        volumes.append(entry)

    refs = []
    for r in sorted((ROOT / "data" / "reference" / "kkzinho").glob("*.jpeg")):
        refs.append(image(str(r.relative_to(ROOT)), 900))
    files["paper"] = THUMBS / "paper.webp"
    jobs.append((ROOT / design["background"], THUMBS / "paper.webp", 1400))

    data = {
        "printer": printer["name"],
        "boxes": {k: [round(x, 1) for x in v] for k, v in boxes.items()},
        "book": {"blurb": cfg["book"]["blurb"], "symbol": image(cfg["book"]["symbol"])},
        "volumes": volumes,
        "spines": figures,
        "skylines": skylines,
        "before": [n for n in pages if f"cover-before-{n}" in files],
        "matter": [k for k in files if k.startswith("page-")],
        "divider": cfg["layout"]["divider"],
        "pages": pages,
        "spineWidths": widths,
        "generated": generated,
        "upscaled": upscaled,
        "compare": [image(c, 1400) for c in options["compare"]],
        "symbols": [s | {"img": image(s["path"])} for s in options["symbols"]],
        "dividers": [d | {"img": image(d["path"])} for d in options["dividers"]],
        "blurbs": options["blurbs"],
        "summaries": read_json(ROOT / "options" / "summaries.json", {}),
        "epigraphs": options["epigraphs"],
        "currentEpigraphs": epigraphs,
        "arcs": [{"number": a["number"], "name": a["name"]} for a in structure["arcs"]],
        "items": items,
        "refs": refs,
    }
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda j: thumb(*j), jobs))
    data["packs"] = write_packs(files)
    (OUT / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copy(ROOT / "tools" / "art_overview.html", OUT / "index.html")
    write_local(data, files)
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(OUT / "index.html", f"({len(files)} images, {len(data['packs'])} packs, {total / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
