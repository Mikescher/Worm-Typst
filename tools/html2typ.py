#!/usr/bin/env python3
"""Convert the chapter HTML files in html/ into Typst sources.

Writes one file per chapter to content/chapters/ and the arc/chapter index to
content/structure.json. Chapters only hold the body text; headings, arc pages
and the like are produced by the template from structure.json.
"""

import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "html"
OUT = ROOT / "content"

SCENE_BREAK = "#scenebreak()"
# The author painted some markers white: a gap between forum threads, not a scene change.
HIDDEN_BREAK = "#hidden[■]"
BREAKS = (SCENE_BREAK, HIDDEN_BREAK)

# Typst markup characters that must not reach the output unescaped.
ESCAPE_ALWAYS = set('\\#$*_`<>@[]~/')
# Characters with markup meaning only at the start of a line.
LINE_START = re.compile(r"^(\s*)([=+\-]|\d+\.)")

# Slips of the original that no rule can repair: chapter number -> (wrong, right) in the HTML.
CORRECTIONS = {
    42: [("looked across the room, &#8221; We", "looked across the room, &#8220;We")],
    53: [("Newter grinned, &#8221; You", "Newter grinned, &#8220;You")],
    120: [("”Noelle, “ Trickster", "“Noelle,” Trickster")],
    256: [("// SimurghNotes:", "// Simurgh<br>Notes:")],
}

# WordPress turns a straight quote the wrong way round, mostly after a hyphen ("I was-“).
CLOSING_QUOTE = re.compile(r"(?<=[^\s(\[“‘—–/])“(?=\s|$|[,.;])")
OPENING_QUOTE = re.compile(r"(?:(?<=\s)|^)”(?=\w)")


def escape_text(s: str) -> str:
    out = []
    for i, ch in enumerate(s):
        if ch in ESCAPE_ALWAYS:
            out.append("\\" + ch)
        elif ch == "-" and (s[i + 1 : i + 2] in ("-", "?") or s[i - 1 : i] == "-"):
            # "--", "---" and "-?" are Typst shorthands (dashes, soft hyphen)
            out.append("\\-")
        else:
            out.append(ch)
    return "".join(out)


class Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.children = []
        self.parent = parent

    def text(self):
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)


class TreeBuilder(HTMLParser):
    VOID = {"br", "img", "hr", "meta", "link", "input"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        self.cur.children.append(node)
        if tag not in self.VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def fix_quotes(node):
    """Turn misdirected double quotes; they can sit in another element than their context."""
    leaves = []

    def collect(n):
        for i, c in enumerate(n.children):
            if isinstance(c, str):
                leaves.append((n, i, c))
            elif c.tag == "br":
                leaves.append((None, 0, "\n"))
            else:
                collect(c)

    collect(node)
    text = "".join(s for _, _, s in leaves)
    fixed = OPENING_QUOTE.sub("“", CLOSING_QUOTE.sub("”", text))
    pos = 0
    for parent, i, s in leaves:
        if parent is not None:
            parent.children[i] = fixed[pos : pos + len(s)]
        pos += len(s)


def style_of(node):
    st = node.attrs.get("style", "") or ""
    return {k.strip(): v.strip() for k, v in (p.split(":", 1) for p in st.split(";") if ":" in p)}


def is_white(node):
    return style_of(node).get("color", "").lower() in ("#ffffff", "#fff", "white")


INLINE_WRAP = {
    "em": "emph",
    "i": "emph",
    "strong": "strong",
    "b": "strong",
    "del": "strike",
    "s": "strike",
    "u": "underline",
}


def render_inline(node) -> str:
    """Render the children of an inline context to Typst markup."""
    parts = []
    for c in node.children:
        if isinstance(c, str):
            parts.append(("text", c))
            continue
        tag = c.tag
        if tag == "br":
            parts.append(("br", None))
            continue
        if tag == "img":
            parts.append(("text", c.attrs.get("alt", "")))
            continue
        inner = render_inline(c)
        st = style_of(c)
        if tag in INLINE_WRAP:
            fn = INLINE_WRAP[tag]
        elif tag == "span" and st.get("text-decoration") == "underline":
            fn = "underline"
        elif tag == "span" and is_white(c):
            fn = "hidden"
        else:
            fn = None
        if fn and inner.strip():
            parts.append(("call", f"#{fn}[{inner}]"))
        else:
            parts.append(("raw", inner))
    return join_parts(parts)


def join_parts(parts) -> str:
    out = ""
    for kind, val in parts:
        if kind == "br":
            out = out.rstrip() + " \\\n"
            continue
        if kind == "text":
            # a line indented with non-breaking spaces
            lead = "#h(1.5em)" if re.match(r"(?:\s?\u00a0){3}", val) and (not out or out.endswith("\\\n")) else ""
            val = re.sub(r"\s+", " ", val.lstrip() if lead else val)
            val = lead + escape_text(val)
        if out.endswith("]") and val[:1] in ".(":
            # "#emph[x].y" or "#emph[x](y)" would continue the expression
            val = "\\" + val
        out += val
    return out


def word_columns(node):
    """The rows of a paragraph whose lines are two words set apart with spaces, else None."""
    if any(not isinstance(c, str) and c.tag != "br" for c in node.children):
        return None
    lines = "".join(c if isinstance(c, str) else "\v" for c in node.children).strip().split("\v")
    rows = [re.fullmatch(r"\s*(\S+)[ \u00a0]{2,}(\S+)\s*", ln) for ln in lines]
    if len(rows) < 2 or not all(rows):
        return None
    return [m.groups() for m in rows]


def finish_paragraph(s: str) -> str:
    lines = [ln.strip() for ln in s.split("\n")]
    lines = [LINE_START.sub(lambda m: m.group(1) + "\\" + m.group(2), ln) for ln in lines]
    s = "\n".join(lines).strip()
    s = re.sub(r"[ \u00a0]{2,}", " ", s)
    s = re.sub(r"^(?:\\\n\s*)+|(?:\s+\\)+$", "", s).strip()
    return s


def is_break_marker(text: str) -> bool:
    return set("".join(text.split())) == {"■"}


def is_nav_link(node) -> bool:
    """A paragraph that holds nothing but a link to another page of the serial."""
    links = [n for n in walk(node) if n.tag == "a"]
    return (
        len(links) == 1
        and links[0].text().strip() == node.text().strip()
        and re.match(r"https?://(wildbow|parahumans)\.wordpress\.com/\d{4}/", links[0].attrs.get("href", "")) is not None
    )


def convert_block(node, out):
    tag = node.tag
    if tag in ("p", "address"):
        if not node.text().strip():
            # remains of the site's previous/next links, never a scene break
            return
        if is_nav_link(node):
            return
        if is_break_marker(node.text()):
            out.append(HIDDEN_BREAK if any(is_white(n) for n in walk(node)) else SCENE_BREAK)
            return
        fix_quotes(node)
        rows = word_columns(node)
        if rows:
            body = "#word-columns(" + ", ".join(f"[{escape_text(w)}]" for row in rows for w in row) + ")"
        else:
            body = finish_paragraph(render_inline(node))
        st = style_of(node)
        pad = int(re.sub(r"\D", "", st.get("padding-left", "0")) or 0)
        centered = st.get("text-align") == "center" or node.attrs.get("align") == "center"
        if centered:
            body = f"#centered[{body}]"
        if pad:
            body = f"#indented({max(1, pad // 30)})[{body}]"
        out.append(body)
    elif tag in ("ul", "ol"):
        items = [c for c in node.children if not isinstance(c, str) and c.tag == "li"]
        for li in items:
            out.append(f"#indented(1)[• {finish_paragraph(render_inline(li))}]")
    elif tag == "blockquote":
        inner = []
        for c in node.children:
            if not isinstance(c, str):
                convert_block(c, inner)
            elif c.strip():
                inner.append(finish_paragraph(escape_text(c)))
        out.extend(f"#indented(1)[{p}]" for p in inner)
    elif tag in ("div", "body"):
        for c in node.children:
            if not isinstance(c, str):
                convert_block(c, out)
    elif tag == "h1":
        pass
    else:
        body = finish_paragraph(render_inline(node))
        if body:
            out.append(body)


def convert_file(path: Path):
    tb = TreeBuilder()
    source = path.read_text(encoding="utf-8")
    for wrong, right in CORRECTIONS.get(int(path.name[:3]), []):
        if source.count(wrong) != 1:
            sys.exit(f"{path.name}: correction does not match once: {wrong}")
        source = source.replace(wrong, right)
    tb.feed(source)
    body = next(n for n in walk(tb.root) if n.tag == "body")
    title = html.unescape(next(n for n in walk(tb.root) if n.tag == "h1").text()).strip()
    blocks = []
    convert_block(body, blocks)
    # collapse runs of breaks and strip them at both ends
    cleaned = []
    for b in blocks:
        if b in BREAKS and (not cleaned or cleaned[-1] in BREAKS):
            continue
        cleaned.append(b)
    while cleaned and cleaned[-1] in BREAKS:
        cleaned.pop()
    words = sum(len(re.findall(r"[\w’']+", html.unescape(re.sub(r"<[^>]+>", " ", b)))) for b in cleaned)
    for i, b in enumerate(cleaned[:-1]):
        if cleaned[i + 1] == SCENE_BREAK:
            cleaned[i] = f"#before-break[{b}]"
    return title, cleaned, words


def walk(node):
    yield node
    for c in node.children:
        if not isinstance(c, str):
            yield from walk(c)


TITLE_RE = re.compile(r"^(?P<arc>[A-Z][a-z]+) (?P<num>\d+|e)\.(?P<sub>\d+)$")


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9.]+", "-", s.lower()).strip("-")


def main():
    files = sorted(SRC.glob("*.html"))
    if not files:
        sys.exit("no html files found")
    chap_dir = OUT / "chapters"
    chap_dir.mkdir(parents=True, exist_ok=True)
    for old in chap_dir.glob("*.typ"):
        old.unlink()

    arcs = []
    for idx, f in enumerate(files, start=1):
        title, blocks, words = convert_file(f)
        m = TITLE_RE.match(title)
        if m:
            name = m.group("arc")
            if not arcs or arcs[-1]["name"] != name:
                arcs.append({"number": len(arcs) + 1, "name": name, "chapters": []})
        elif not arcs:
            sys.exit(f"interlude before first arc: {title}")
        fname = f"{idx:03d}-{slug(title)}.typ"
        header = f'// Generated by tools/html2typ.py from html/{f.name}\n#import "/template/markup.typ": *\n\n'
        (chap_dir / fname).write_text(header + "\n\n".join(blocks) + "\n", encoding="utf-8")
        arcs[-1]["chapters"].append(
            {
                "index": idx,
                "title": title,
                "file": f"chapters/{fname}",
                "interlude": not bool(m),
                "words": words,
            }
        )

    for a in arcs:
        a["words"] = sum(c["words"] for c in a["chapters"])
    (OUT / "structure.json").write_text(json.dumps({"arcs": arcs}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    total = sum(a["words"] for a in arcs)
    print(f"{len(files)} chapters, {len(arcs)} arcs, {total} words")
    for a in arcs:
        print(f"  {a['number']:2d} {a['name']:<14} {len(a['chapters']):3d} ch {a['words']:7d} words")


if __name__ == "__main__":
    main()
