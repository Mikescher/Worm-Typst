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
#let cast = toml("/content/cast.toml").character

#let vol-no = int(sys.inputs.at("volume", default: "1"))
#let vol = cfg.volume.find(v => v.number == vol-no)
#let printer = printers.at(cfg.layout.printer)
#let arcs = structure.arcs.filter(a => a.number >= vol.arcs.at(0) and a.number <= vol.arcs.at(1))
#let mm(x) = x * 1mm

#let serif = "EB Garamond"
#let emoji = (name: "Noto Emoji", covers: regex("[\u{1F600}-\u{1F64F}]"))
#let display = "Cinzel"
#let roman(n) = numbering("I", n)
#let spaced = cfg.layout.paragraph-style == "spaced"

#set document(
  title: cfg.book.title + " – Book " + roman(vol-no) + ": " + vol.title,
  author: cfg.book.author,
)

#set text(font: (serif, emoji), size: eval(cfg.layout.font-size), lang: "en", region: "US", number-type: "old-style")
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
// next arc page are the blank fillers of pagebreak(to: "odd"). So is every page
// without content of its own before the first arc.
#let is-filler-page() = {
  let p = here().page()
  let ends = query(selector(<part-end>).before(here()))
  if ends.len() == 0 { return query(selector(<part-start>).before(here())).len() == 0 }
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
  // the longest titles are a little wider than the line: make them smaller instead of breaking them
  layout(size => {
    let title(s) = text(font: serif, weight: 700, size: s, number-type: "lining", it.body)
    let width = measure(title(1.75em)).width
    align(center, title(1.75em * calc.min(1, size.width / width)))
  })
  v(-0.35em)
  line(length: 100%, stroke: 0.6pt)
  v(0.8em)
}

// ---------------------------------------------------------------- front matter
// sized by height: the emblems differ in width
#let symbol-image(height, of: vol) = {
  let symbol = of.at("symbol", default: cfg.book.symbol)
  if symbol != "" {
    image("/" + symbol, height: height)
  } else {
    text(size: height * 0.6, "■")
  }
}

// Sets the text as narrow as it goes without needing another line, so that no
// single word is left over on the last one.
#let balanced(body) = layout(size => {
  let height(w) = measure(block(width: w, body)).height
  let full = size.width * 84%
  let w = full
  while w > full * 0.4 and height(w - 1mm) == height(full) { w -= 1mm }
  block(width: w, body)
})

#let half-title-page() = page(header: none, footer: none, margin: (x: 18mm, y: 25mm))[
  #v(1fr)
  #align(center, text(font: display, weight: 600, size: 20pt, tracking: 0.08em, upper(cfg.book.title)))
  #v(2.4fr)
]

#let series-page() = page(header: none, footer: none, margin: (x: 18mm, y: 25mm))[
  #set par(justify: false)
  #v(1fr)
  #align(center, {
    text(font: display, size: 13pt, tracking: 0.06em)[#cfg.book.title in eight books]
    v(9mm)
    grid(
      columns: (9mm, auto, auto),
      column-gutter: (5mm, 12mm),
      row-gutter: 5.5mm,
      align: (center + horizon, left + horizon, right + horizon),
      ..cfg.volume.map(v => {
        let weight = if v.number == vol-no { 700 } else { 400 }
        (
          symbol-image(7mm, of: v),
          text(font: display, size: 11pt, weight: weight, number-type: "lining")[#roman(v.number) #h(0.4em) #v.title],
          text(font: display, size: 9pt, weight: weight, number-type: "lining")[Arcs #v.arcs.at(0)–#v.arcs.at(1)],
        )
      }).flatten(),
    )
  })
  #v(1.6fr)
]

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
  #balanced[
    The book you're holding is a fan-made print of the web serial *#cfg.book.title*,
    made for personal use only. It is not to be sold, purchased or marketed in
    any shape or form.
  ]

  All rights belong to its author, #cfg.book.author.

  Read and support the original at \
  #link(cfg.book.url)

  #if cfg.book.at("author-note", default: "") != "" {
    v(1em)
    balanced(emph(cfg.book.author-note))
  }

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

// ---------------------------------------------------------------- closing pages
#let colophon-page() = page(header: none, footer: none, margin: (x: 26mm, y: 25mm))[
  #set par(justify: false, spacing: 1.3em)
  #set text(size: 9.5pt, hyphenate: false)
  #v(1fr)
  #align(center)[
    #text(font: display, size: 11pt, tracking: 0.06em)[Colophon]
    #v(0.6em)
    The text is set in EB Garamond by Georg Duffner and Octavio Pardo, the titles in
    Cinzel by Natanael Gama. The cover uses Archivo Black by Héctor Gatti and Rubik Dirt
    by Hubert & Fischer and NaN.

    Typeset by #cfg.book.typeset-by (#cfg.book.typeset-url) with Typst.

    #cfg.book.art-credits
  ]
  #[#metadata(none) <content-end>]
]

// The characters who have appeared by the end of this volume. The pages follow the last
// <part-end>, so the normal header and footer would treat them as fillers.
#let cast-pages() = {
  let header = context {
    let p = here().page()
    if query(<cast-start>).first().location().page() == p { return }
    set text(font: display, size: 0.72em, tracking: 0.06em, number-type: "lining")
    align(center, if calc.even(p) { upper(cfg.book.title) + " · Book " + roman(vol-no) } else [Cast])
  }
  let footer = context align(center, text(size: 0.85em, counter(page).display()))
  page(header: header, footer: footer)[
    #[#metadata(none) <cast-start>]
    #heading(level: 1, outlined: true)[Cast]
    #v(4mm)
    #align(center, text(font: display, size: 17pt, tracking: 0.04em)[Cast])
    #v(1mm)
    #align(center, text(size: 9.5pt, style: "italic")[Characters who have appeared by the end of this book, as described by #cfg.book.author-short])
    #v(5mm)
    #set text(size: 9.5pt)
    #set par(leading: 0.55em, spacing: 0.8em, first-line-indent: 0pt, hanging-indent: 1.2em)
    #for c in cast.filter(c => c.arc <= vol.arcs.at(1)) {
      par[*#c.name* – #c.text]
    }
  ]
}

// The last volume ends on its emblem alone; the others name the next one on the
// facing page.
#let closing-pages() = {
  let next = cfg.volume.find(v => v.number == vol-no + 1)
  if next == none {
    pagebreak(to: "odd", weak: true)
    page(header: none, footer: none, align(center + horizon)[#[#metadata(none) <closing-start>]#symbol-image(24mm)])
  } else {
    pagebreak(to: "even", weak: true)
    page(header: none, footer: none, margin: (x: 18mm, y: 25mm))[
      #[#metadata(none) <closing-start>]
      #set align(center)
      #v(1fr)
      #symbol-image(24mm)
      #v(8mm)
      #text(font: display, weight: 600, size: 17pt)[End of Book #roman(vol-no)]
      #v(0.1em)
      #skew(ax: -12deg, text(font: display, size: 14pt)["#vol.title"])
      #v(1.6fr)
    ]
    page(header: none, footer: none, margin: (x: 18mm, y: 25mm))[
      #set align(center)
      #set par(justify: false)
      #v(1fr)
      #text(size: 11pt, style: "italic")[The story continues in]
      #v(4mm)
      #text(font: display, weight: 600, size: 17pt)[Book #roman(next.number)]
      #v(0.1em)
      #skew(ax: -12deg, text(font: display, size: 14pt)["#next.title"])
      #v(14mm)
      #balanced(text(size: 12pt, hyphenate: false)["#next.teaser.quote"])
      #v(0.2em)
      #text(size: 11pt)[– #next.teaser.by]
      #v(1.6fr)
    ]
  }
  if cfg.layout.cast { cast-pages() }
  colophon-page()
}

// ---------------------------------------------------------------- arc page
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
#half-title-page()
#series-page()
#title-page()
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

#closing-pages()

// pad to the page multiple the printer requires; <content-end> is on the last page with
// content, since on a page of its own it would move with the padding
#context {
  let m = printer.at("page-multiple", default: 1)
  let last = locate(<content-end>).page()
  let missing = calc.rem(m - calc.rem(last, m), m)
  for _ in range(missing) { page(header: none, footer: none)[] }
}
