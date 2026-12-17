// Interior of one volume.
// typst compile --root . --font-path fonts --input volume=1 template/interior.typ

#let cfg = {
  let c = toml("/book.toml")
  // layout: JSON object replacing fields of [layout], for trying out variants
  c.layout += json(bytes(sys.inputs.at("layout", default: "{}")))
  c
}
#let printers = toml("/printers.toml")
#let structure = json("/content/structure.json")
#let epigraphs = toml("/content/epigraphs.toml")

#let vol-no = int(sys.inputs.at("volume", default: "1"))
#let vol = cfg.volume.find(v => v.number == vol-no)
#let printer = printers.at(cfg.layout.printer)
#let arcs = structure.arcs.filter(a => a.number >= vol.arcs.at(0) and a.number <= vol.arcs.at(1))
#let mm(x) = x * 1mm

#let serif = "EB Garamond"
#let display = "Cinzel"
#let roman(n) = numbering("I", n)
#let spaced = cfg.layout.paragraph-style == "spaced"

#set document(
  title: cfg.book.title + " – Book " + roman(vol-no) + ": " + vol.title,
  author: cfg.book.author,
)

#set text(font: serif, size: eval(cfg.layout.font-size), lang: "en", region: "US", number-type: "old-style")
#set par(
  justify: true,
  leading: 0.62em,
  spacing: if spaced { 1.05em } else { 0.62em },
  first-line-indent: if spaced { 0pt } else { (amount: 1.2em, all: false) },
)
#set smartquote(enabled: true)
#set text(hyphenate: true)

// ---------------------------------------------------------------- markers
// <part-end> sits at the very end of each arc, so pages between it and the
// next arc page are the blank fillers of pagebreak(to: "odd").
#let is-filler-page() = {
  let p = here().page()
  let ends = query(selector(<part-end>).before(here()))
  if ends.len() == 0 { return false }
  let end-page = ends.last().location().page()
  let starts = query(selector(<part-start>).before(here()))
  let start-page = if starts.len() > 0 { starts.last().location().page() } else { 0 }
  end-page < p and start-page <= end-page
}

#let header-content() = context {
  if not cfg.layout.running-headers or is-filler-page() { return }
  let p = here().page()
  let starts = query(heading.where(level: 2)).filter(h => h.location().page() == p)
  if starts.len() > 0 { return }
  let prev = query(selector(heading.where(level: 2)).before(here()))
  if prev.len() == 0 { return }
  set text(font: display, size: 0.72em, tracking: 0.06em, number-type: "lining")
  if calc.even(p) {
    align(center, upper(cfg.book.title) + " · Book " + roman(vol-no))
  } else {
    align(center, prev.last().body)
  }
}

#let footer-content() = context {
  if is-filler-page() { return }
  align(center, text(size: 0.85em, counter(page).display()))
}

#set page(
  width: mm(printer.trim-width),
  height: mm(printer.trim-height),
  margin: (
    inside: mm(printer.inside-margin),
    outside: mm(printer.outside-margin),
    top: mm(printer.top-margin),
    bottom: mm(printer.bottom-margin),
  ),
  header: header-content(),
  footer: footer-content(),
  header-ascent: 40%,
  footer-descent: 35%,
)

// ---------------------------------------------------------------- headings
#show heading.where(level: 1): it => none

#show heading.where(level: 2): it => {
  pagebreak(weak: true)
  v(0.5em)
  align(center, text(font: serif, weight: 700, size: 1.75em, number-type: "lining", it.body))
  v(-0.35em)
  line(length: 100%, stroke: 0.6pt)
  v(0.8em)
}

// ---------------------------------------------------------------- front matter
// sized by height: the emblems differ in width
#let symbol-image(height) = {
  let symbol = vol.at("symbol", default: cfg.book.symbol)
  if symbol != "" {
    image("/" + symbol, height: height)
  } else {
    text(size: height * 0.6, "■")
  }
}

#let title-page() = page(header: none, footer: none, margin: (x: 18mm, y: 25mm))[
  #set par(justify: false)
  #v(1fr)
  #align(center)[
    #text(font: display, weight: 700, size: 46pt, upper(cfg.book.title))
    #v(0.2em)
    #text(font: display, weight: 600, size: 22pt)[Book #roman(vol-no)]
    #v(0.1em)
    #skew(ax: -12deg, text(font: display, weight: 500, size: 19pt)["#vol.title"])
  ]
  #v(2fr)
  #align(center, text(font: display, size: 11pt)[By #cfg.book.author])
]

#let notice-page() = page(header: none, footer: none, margin: (x: 22mm, y: 30mm))[
  #set par(justify: false, spacing: 1.6em)
  #set align(center + horizon)
  #set text(size: 10.5pt)
  The book you're holding is a fan-made print of the web serial *#cfg.book.title*,
  made for personal use only. It is not to be sold, purchased or marketed in
  any shape or form.

  All rights belong to its author, #cfg.book.author.

  Read and support the original at \
  #link(cfg.book.url)

  #v(2em)
  #set text(size: 8.5pt)
  Typeset by #cfg.book.typeset-by (#cfg.book.typeset-url) with Typst. \
  #text(hyphenate: false, cfg.book.art-credits)

  #if cfg.book.at("publisher-logo", default: "") != "" {
    place(bottom + center, image("/" + cfg.book.publisher-logo, width: 26mm))
  }
]

#let toc-page() = page(header: none, footer: none)[
  #v(4mm)
  #align(center, text(font: display, size: 17pt, tracking: 0.04em)[Table of Contents])
  #v(10mm)
  #show outline.entry.where(level: 1): it => {
    v(if cfg.layout.toc-depth > 1 { 0.9em } else { 1.6em }, weak: true)
    set text(font: display, size: 10.5pt, number-type: "lining")
    it
  }
  #show outline.entry.where(level: 2): it => {
    set text(size: 9.5pt)
    it
  }
  #outline(title: none, depth: cfg.layout.toc-depth, indent: 1.2em)
]

// ---------------------------------------------------------------- arc page
// Sets the text as narrow as it goes without needing another line, so that no
// single word is left over on the last one.
#let balanced(body) = layout(size => {
  let height(w) = measure(block(width: w, body)).height
  let full = size.width * 84%
  let w = full
  while w > full * 0.4 and height(w - 1mm) == height(full) { w -= 1mm }
  block(width: w, body)
})

#let arc-page(arc) = {
  pagebreak(to: "odd", weak: true)
  page(header: none, footer: none, margin: 12mm)[
    #[#metadata(arc.number) <part-start>]
    #heading(level: 1, outlined: true)[Arc #roman(arc.number): #arc.name]
    #rect(width: 100%, height: 100%, stroke: 0.8pt, inset: 10mm)[
      #set par(justify: false)
      #set align(center)
      #v(1fr)
      #text(font: display, weight: 700, size: 34pt)[Arc #roman(arc.number)]
      #v(0.6em)
      #skew(ax: -12deg, text(font: display, size: 20pt)["#arc.name"])
      #v(1.5fr)
      #let ep = epigraphs.at(str(arc.number), default: none)
      #if ep != none [
        #balanced(text(size: 12pt, hyphenate: false)["#ep.quote"])
        #v(0.2em)
        #text(size: 11pt)[– #ep.by]
      ]
      #v(1fr)
      #symbol-image(24mm)
      #v(0.6fr)
    ]
  ]
}

// ---------------------------------------------------------------- body
#title-page()
#page(header: none, footer: none)[]
#notice-page()
#toc-page()

#for arc in arcs {
  arc-page(arc)
  for ch in arc.chapters {
    heading(level: 2, outlined: cfg.layout.toc-depth > 1, ch.title)
    include "/content/" + ch.file
  }
  [#metadata(arc.number) <part-end>]
}

// pad to the page multiple the printer requires
#[#metadata(none) <content-end>]
#context {
  let m = printer.at("page-multiple", default: 1)
  let last = locate(<content-end>).page()
  let missing = calc.rem(m - calc.rem(last, m), m)
  for _ in range(missing) { page(header: none, footer: none)[] }
}
