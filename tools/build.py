#!/usr/bin/env python3
"""Build the print PDFs.

  tools/build.py convert            html/ -> content/ (overwrites manual edits!)
  tools/build.py interior [VOL...]  out/worm-N-interior.pdf
  tools/build.py cover [VOL...]     out/worm-N-cover.pdf (builds missing interiors first)
  tools/build.py all [VOL...]       interior + cover
  tools/build.py pages              page count and spine width per volume
  tools/build.py spines             out/spines-preview.png: all spines side by side
  tools/build.py check              effective resolution of the cover art
"""

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"


def load_cfg():
    with open(ROOT / "book.toml", "rb") as f:
        cfg = tomllib.load(f)
    with open(ROOT / "printers.toml", "rb") as f:
        printers = tomllib.load(f)
    return cfg, printers[cfg["layout"]["printer"]]


def typst(entry, output, inputs, extra=()):
    cmd = ["typst", "compile", "--root", str(ROOT), "--font-path", str(ROOT / "fonts"), "--ignore-system-fonts", *extra]
    for k, v in inputs.items():
        cmd += ["--input", f"{k}={v}"]
    cmd += [str(ROOT / entry), str(output)]
    subprocess.run(cmd, check=True)


def page_count(pdf: Path) -> int:
    data = pdf.read_bytes()
    counts = [int(x) for x in re.findall(rb"/Type\s*/Pages\b.*?/Count\s+(\d+)", data, re.S)]
    if not counts:
        counts = [int(x) for x in re.findall(rb"/Count\s+(\d+)", data)]
    if not counts:
        raise RuntimeError(f"cannot read page count of {pdf}")
    return max(counts)


def spine_width(printer, pages: int) -> float:
    """Spine width in mm for a given page count."""
    table = printer.get("spine-table")
    if table:
        for max_pages, width in table:
            if pages <= max_pages:
                return float(width)
        raise ValueError(f"{pages} pages exceed the spine table")
    return pages * printer["spine-per-page"] + printer.get("spine-extra", 0.0)


def inside_margin(cfg, printer, vol):
    v = next(x for x in cfg["volume"] if x["number"] == vol)
    return v.get("inside-margin", printer["inside-margin"])


def inside_margin_min(printer, pages: int) -> float:
    for max_pages, margin in printer.get("inside-margin-min", []):
        if pages <= max_pages:
            return float(margin)
    return 0.0


def interior_pdf(vol):
    return OUT / f"worm-{vol}-interior.pdf"


def build_interior(vol):
    OUT.mkdir(exist_ok=True)
    out = interior_pdf(vol)
    print(f"interior {vol} ...", flush=True)
    typst("template/interior.typ", out, {"volume": vol})
    return page_count(out)


def volume_pages(volumes, build_missing=True):
    pages = {}
    for v in volumes:
        pdf = interior_pdf(v)
        if not pdf.exists() and build_missing:
            build_interior(v)
        pages[v] = page_count(pdf)
    return pages


def flat_cover(pdf, inputs, ppi):
    """The cover as a single picture on a page of the same size."""
    png, jpg, page = (pdf.with_suffix(s) for s in (".flat.png", ".flat.jpg", ".flat.typ"))
    typst("template/cover.typ", pdf, inputs)
    w, h = map(float, re.search(rb"/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)", pdf.read_bytes()).groups())
    typst("template/cover.typ", png, inputs, extra=["--ppi", str(ppi)])
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-pix_fmt", "yuvj444p", "-q:v", "1", str(jpg)], check=True)
    page.write_text(
        f"#set page(width: {w}pt, height: {h}pt, margin: 0pt)\n"
        f'#image("{jpg.name}", width: 100%, height: 100%, fit: "stretch")\n'
    )
    typst(page.relative_to(ROOT), pdf, {})
    for f in (png, jpg, page):
        f.unlink()


def build_cover(cfg, printer, vol, all_pages):
    # the spine panorama needs every volume's spine width, not just this one
    widths = {v: spine_width(printer, p) for v, p in all_pages.items()}
    print(f"cover {vol} (spine {widths[vol]:.2f} mm) ...", flush=True)
    inputs = {"volume": vol, "spines": json.dumps({str(k): round(w, 3) for k, w in widths.items()})}
    if printer.get("cover-format", "pdf") == "pdf":
        pdf = OUT / f"worm-{vol}-cover.pdf"
        if "cover-flatten-ppi" in printer:
            flat_cover(pdf, inputs, printer["cover-flatten-ppi"])
        else:
            typst("template/cover.typ", pdf, inputs)
        return
    # raster upload (epubli): 300 dpi JPG
    png = OUT / f"worm-{vol}-cover.png"
    typst("template/cover.typ", png, inputs, extra=["--ppi", "300"])
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-q:v", "1", str(OUT / f"worm-{vol}-cover.jpg")],
        check=True,
    )


def spines_preview(cfg, printer, all_pages, ppi=100, panorama=None, out=OUT / "spines-preview.png"):
    widths = {v: spine_width(printer, p) for v, p in all_pages.items()}
    edge = printer["bleed"] + printer.get("wrap", 0.0)
    panel = printer["trim-width"] + printer.get("board-extra-width", 0.0)
    px = ppi / 25.4
    parts = []
    for v in sorted(widths):
        png = OUT / f"{out.stem}-{v}.png"
        inputs = {"volume": v, "spines": json.dumps({str(k): w for k, w in widths.items()}), "panorama": json.dumps(panorama or {})}
        typst("template/cover.typ", png, inputs, extra=["--ppi", str(ppi)])
        x, w = round((edge + panel) * px), round(widths[v] * px)
        cropped = OUT / f"{out.stem}-{v}-crop.png"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(png), "-vf", f"crop={w}:ih:{x}:0", str(cropped)], check=True)
        png.unlink()
        parts.append(cropped)
    args = ["ffmpeg", "-loglevel", "error", "-y"]
    for p in parts:
        args += ["-i", str(p)]
    gap = "".join(f"[{i}]pad=iw+6:ih:3:0:white[p{i}];" for i in range(len(parts)))
    args += ["-filter_complex", gap + "".join(f"[p{i}]" for i in range(len(parts))) + f"hstack=inputs={len(parts)}", str(out)]
    subprocess.run(args, check=True)
    for p in parts:
        p.unlink()
    print(out)


def image_size(path: Path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    w, h = out.split(",")[:2]
    return int(w), int(h)


def check_art(cfg, printer):
    """Print the effective dpi of every cover image (300 is ideal, < 200 visibly soft)."""
    with open(ROOT / "cover.toml", "rb") as f:
        design = tomllib.load(f)
    panel_w = printer["trim-width"] + printer.get("board-extra-width", 0.0)
    fr, bk = design["front"], design["back"]
    boxes = {
        "front": (panel_w - 2 * fr["art-inset-x"], fr["art-height"]),
        "back": (panel_w - 2 * bk["art-inset-x"], bk["art-height"]),
    }
    for v in cfg["volume"]:
        for side, (bw, bh) in boxes.items():
            path = v.get(f"{side}-art", "")
            if not path:
                print(f"volume {v['number']} {side}: missing")
                continue
            w, h = image_size(ROOT / path)
            zoom = v.get(f"{side}-zoom", 1.0)
            scale_mm_per_px = max(bw / w, bh / h) * zoom
            dpi = 25.4 / scale_mm_per_px
            flag = "" if dpi >= 250 else ("  <- soft" if dpi >= 150 else "  <- LOW")
            print(f"volume {v['number']} {side}: {w}x{h} px -> {dpi:4.0f} dpi  {path}{flag}")


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    cmd, vols = args[0], [int(a) for a in args[1:]]
    cfg, printer = load_cfg()
    all_vols = [v["number"] for v in cfg["volume"]]
    vols = vols or all_vols

    if cmd == "convert":
        subprocess.run([sys.executable, str(ROOT / "tools" / "html2typ.py")], check=True)
    elif cmd in ("interior", "all"):
        for v in vols:
            n = build_interior(v)
            print(f"  {n} pages")
            if n > printer.get("max-pages", 10**6):
                print(f"  WARNING: more than {printer['max-pages']} pages")
            need = inside_margin_min(printer, n)
            have = inside_margin(cfg, printer, v)
            if have < need:
                print(f"  WARNING: inside margin {have} mm, {n} pages need {need} mm (inside-margin in book.toml)")
        if cmd == "all":
            pages = volume_pages(all_vols)
            for v in vols:
                build_cover(cfg, printer, v, pages)
    elif cmd == "cover":
        pages = volume_pages(all_vols)
        for v in vols:
            build_cover(cfg, printer, v, pages)
    elif cmd == "spines":
        spines_preview(cfg, printer, volume_pages(all_vols))
    elif cmd == "check":
        check_art(cfg, printer)
    elif cmd == "pages":
        pages = volume_pages(all_vols, build_missing=False)
        for v in vols:
            print(f"volume {v}: {pages[v]} pages, spine {spine_width(printer, pages[v]):.2f} mm")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
