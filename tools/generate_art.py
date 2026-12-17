#!/usr/bin/env python3
"""Generate cover pictures with the OpenAI image API (paid, needs a key).

  tools/generate_art.py motifs.json OUTDIR [SLUG...]

motifs.json: list of {"slug", "side": "front"|"back"|"spine"|"skyline", "motif",
"people": optional, a key of PEOPLE,
"style": a key of SPINE_STYLES, for spines and skylines, "refs": optional, pictures to rework, relative to the repository}. Finished files are skipped, so a rerun only buys what is missing. The key comes from
OPENAI_API_KEY or the git-ignored out/openai.key.
"""

import base64
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = os.environ.get("IMAGE_MODEL", "gpt-image-2.6-sunburst")
QUALITY = os.environ.get("IMAGE_QUALITY", "high")
USD_PER_OUTPUT_TOKEN = 30 / 1e6
# multiples of 16, 300 dpi at the print boxes of cover.toml
SIZES = {"front": "1664x2640", "back": "1664x1040", "spine": "1664x2640", "skyline": "3072x1024"}

STYLE = (
    "Painterly digital illustration with visible loose brushwork, for a book cover. Muted grey-green to "
    "blue-grey palette, overcast stormy light with a pale glow behind the subject, strong dark silhouettes, "
    "exactly one small warm amber accent, fine particles drifting in the air, low camera. Quiet and ominous. "
    "Insects are anatomically correct. No text, no lettering, no signature, no border."
)
PEOPLE = {
    False: "No people.",
    True: "The person is an original, ordinary adult in plain everyday or work clothes: no mask, no costume, no powers.",
    "character": "Every figure is fully clothed or armoured and looks exactly as described, serious and not glamorous.",
}
LAYOUT = {
    "front": "Portrait. The main subject sits in the upper two thirds; the bottom quarter is calm, pale mist.",
    "back": "Landscape, wide calm composition.",
    "spine": (
        "A single isolated cut-out figure on a fully transparent background: no scenery, no fog, no ground, no shadow. "
        "Portrait, seen from the head to the middle of the thighs; the lower edge of the image cuts the legs off cleanly. "
        "The figure stands in the right half and faces left, the wind blows the hair far to the left. The head is near the "
        "top, nothing touches the left or top edge."
    ),
    "skyline": (
        "Very wide horizontal strip, seen straight on from far away at eye level, no perspective. The buildings stand in one "
        "unbroken row from the left edge to the right edge, shoulder to shoulder, and are cut off by both edges. They fill "
        "only the lower half; the bottom edge is completely covered by buildings, without street, water or ground. "
        "Everything above the roofs is fully transparent: no sky, no clouds, no fog, no glow, no shadow."
    ),
}
SPINE_STYLES = {
    "painted": (
        "Painterly digital illustration with visible loose brushwork, muted grey-green to blue-grey palette with deep "
        "blacks, crisp outer silhouette. No text, no lettering on clothes, no signature, no border."
    ),
    "flat": (
        "Flat vector-like illustration with clean dark outlines, few flat colours, hard-edged shadows and no gradients. "
        "No text, no lettering on clothes, no signature, no border."
    ),
}


def api_key():
    return os.environ.get("OPENAI_API_KEY") or (ROOT / "out" / "openai.key").read_text().strip()


def request(body, refs):
    """JSON for a new picture, a multipart form when reference pictures go along."""
    base = "https://api.openai.com/v1/images/"
    auth = {"Authorization": f"Bearer {api_key()}"}
    if not refs:
        return urllib.request.Request(
            base + "generations", json.dumps(body).encode(), auth | {"Content-Type": "application/json"}
        )
    mark = uuid.uuid4().hex
    parts = [f'--{mark}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in body.items()]
    for i, ref in enumerate(refs):
        mime = "image/png" if ref.endswith(".png") else "image/jpeg"
        head = f'--{mark}\r\nContent-Disposition: form-data; name="image[]"; filename="{i}.{mime[6:]}"\r\nContent-Type: {mime}\r\n\r\n'
        parts.append(head.encode() + (ROOT / ref).read_bytes() + b"\r\n")
    parts.append(f"--{mark}--\r\n".encode())
    return urllib.request.Request(
        base + "edits", b"".join(parts), auth | {"Content-Type": f"multipart/form-data; boundary={mark}"}
    )


def generate(entry, outdir):
    out = outdir / f"{entry['slug']}.png"
    if out.exists():
        return 0.0
    body = {
        "model": MODEL,
        "prompt": f"{entry['motif']} {LAYOUT[entry['side']]} {PEOPLE[entry.get('people', False)]} {SPINE_STYLES.get(entry.get('style'), STYLE)}",
        "size": SIZES[entry["side"]],
        "quality": QUALITY,
        "n": 1,
    }
    if entry["side"] in ("spine", "skyline"):
        body["background"] = "transparent"
    req = request(body, entry.get("refs"))
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        print(f"{entry['slug']}: HTTP {e.code} {e.read().decode(errors='replace')[:400]}", flush=True)
        return 0.0
    out.write_bytes(base64.b64decode(data["data"][0]["b64_json"]))
    usage = data.get("usage", {})
    usd = usage.get("output_tokens", 0) * USD_PER_OUTPUT_TOKEN
    print(f"{entry['slug']}: {usage.get('output_tokens')} tokens, ${usd:.3f}", flush=True)
    return usd


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    motifs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    outdir = Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    wanted = set(sys.argv[3:])
    jobs = [m for m in motifs if not wanted or m["slug"] in wanted]
    with ThreadPoolExecutor(4) as ex:
        total = sum(ex.map(lambda m: generate(m, outdir), jobs))
    print(f"total ${total:.2f}")


if __name__ == "__main__":
    main()
