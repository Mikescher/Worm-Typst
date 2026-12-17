// Full cover wrap (back + spine + front) of one volume.
// typst compile --root . --font-path fonts --input volume=1 --input spines='{"1":40.5,...}' template/cover.typ
//
// All spines together form one panorama: volume N shows the slice of it that
// starts at the summed spine widths of volumes 1..N-1. That is why every
// volume's spine width is needed, not just this one's.

#import "skyline.typ": skyline

#let cfg = toml("/book.toml")
#let printers = toml("/printers.toml")
#let design = {
  let d = toml("/cover.toml")
  // panorama: JSON object replacing fields of [panorama], for trying out variants
  d.panorama += json(bytes(sys.inputs.at("panorama", default: "{}")))
  d
}

#let vol-no = int(sys.inputs.at("volume", default: "1"))
// overrides: JSON object replacing fields of the volume, for trying out variants
#let vol = cfg.volume.find(v => v.number == vol-no) + json(bytes(sys.inputs.at("overrides", default: "{}")))
#let printer = printers.at(cfg.layout.printer)
#let roman(n) = numbering("I", n)
#let mm(x) = x * 1mm

#let spines = {
  let raw = json(bytes(sys.inputs.at("spines", default: "{}")))
  let d = (:)
  for v in cfg.volume {
    d.insert(str(v.number), raw.at(str(v.number), default: 35.0))
  }
  d
}
#let spine-w(n) = mm(spines.at(str(n)))
#let spine-offset(n) = cfg.volume.filter(v => v.number < n).map(v => spine-w(v.number)).sum(default: 0mm)
#let panorama-width = cfg.volume.map(v => spine-w(v.number)).sum()

// ---------------------------------------------------------------- geometry
#let bleed = mm(printer.bleed)
#let wrap = mm(printer.at("wrap", default: 0.0))
#let groove = mm(printer.at("hinge-groove", default: 0.0))
// front and back panels are the boards, which overhang the text block
#let panel-w = mm(printer.trim-width + printer.at("board-extra-width", default: 0.0))
#let panel-h = mm(printer.trim-height + printer.at("board-extra-height", default: 0.0))
#let edge = bleed + wrap
#let spine = spine-w(vol-no)

#let total-w = 2 * (edge + panel-w) + spine
#let total-h = panel-h + 2 * edge
#let back-x = edge
#let spine-x = edge + panel-w
#let front-x = spine-x + spine

// the PRT case file in place of the imprint on the back
#let show-dossier = sys.inputs.at("dossier", default: repr(design.back.dossier)) == "true"
#let show-guides = sys.inputs.at("guides", default: "false") == "true"

#set page(width: total-w, height: total-h, margin: 0pt)
#set text(font: "EB Garamond")

// ---------------------------------------------------------------- helpers
// Scales the image to cover width x height; focus (0..1, 0..1) picks which
// part stays visible when the aspect ratios differ or zoom > 1 crops further.
#let art(path, width: auto, height: auto, focus: (0.5, 0.5), zoom: 1.0, label: "") = {
  if path == "" or path == none {
    return rect(width: width, height: height, fill: luma(200), stroke: none, align(center + horizon, text(
      fill: luma(90),
      size: 10pt,
      "missing art: " + label,
    )))
  }
  context {
    let natural = measure(image("/" + path))
    let scale = calc.max(width / natural.width, height / natural.height) * zoom
    let w = natural.width * scale
    let h = natural.height * scale
    box(width: width, height: height, clip: true, place(top + left, dx: -(w - width) * focus.at(0), dy: -(h - height) * focus.at(1), image(
      "/" + path,
      width: w,
      height: h,
    )))
  }
}

#let background(width, height) = {
  if design.background != "" {
    image("/" + design.background, width: width, height: height, fit: "cover")
  } else {
    rect(width: width, height: height, fill: luma(244), stroke: none)
  }
}

// ---------------------------------------------------------------- panorama
// Everything that spans the spines, positioned in panorama coordinates
// (x = 0 is the left edge of volume 1's spine, y = 0 the top trim edge).
#let panorama() = {
  let pano = design.panorama
  let h = panel-h
  // character art on the last spines
  let from = spine-offset(pano.character-from)
  if pano.character != "" {
    let max-w = panorama-width - from - mm(pano.character-dx) + mm(pano.character-right)
    let max-h = h + edge - mm(pano.character-dy)
    let figure(w) = image("/" + pano.character, width: w)
    context {
      let size = measure(figure(max-w))
      let w = max-w * calc.min(1, max-h / size.height)
      place(bottom + right, dx: mm(pano.character-right), dy: edge, figure(w))
    }
  }
  // Title and byline are sized so that the spine edges hit chosen glyph
  // positions: an edge through the middle of a title letter, and an edge in
  // the gap between two byline letters.
  context {
    let lettering(size, body) = text(
      font: pano.title-font,
      weight: pano.title-weight,
      size: size,
      fill: rgb(pano.title-color),
      top-edge: "cap-height",
      bottom-edge: "baseline",
      upper(body),
    )
    let width(body) = measure(lettering(100pt, body)).width
    let clusters = cfg.book.title.clusters()
    let n = pano.title-split-letter

    let title-x = spine-offset(pano.title-from) + mm(pano.title-inset)
    let to-middle = (width(clusters.slice(0, n - 1).join()) + width(clusters.slice(0, n).join())) / 2
    let title-size = 100pt * ((spine-offset(pano.title-split-before) - title-x) / to-middle)
    let title = lettering(title-size, cfg.book.title)
    place(top + left, dx: title-x, dy: mm(pano.title-y), title)

    let name = cfg.book.author-short
    let name-x = spine-offset(pano.byline-from) + mm(pano.byline-inset)
    let to-gap = width(name.clusters().slice(0, pano.byline-split-after).join())
    let name-size = 100pt * ((spine-offset(pano.byline-from + 1) - name-x) / to-gap)
    let by-width = measure(lettering(name-size, "By ")).width
    let byline-y = mm(pano.title-y) + measure(title).height + mm(pano.byline-gap)
    place(top + left, dx: name-x - by-width, dy: byline-y, lettering(name-size, "By " + name))
  }
  // volume numbers, centred on each spine
  for v in cfg.volume {
    place(top + left, dx: spine-offset(v.number), dy: mm(pano.number-y), box(width: spine-w(v.number), align(
      center,
      text(font: pano.number-font, size: mm(pano.number-size), fill: rgb(pano.title-color), str(v.number)),
    )))
  }
}

// The skyline runs around the whole cover. On the spine it is the slice of the
// panorama; the boards show what comes before and after it.
#let skyline-band() = {
  let pano = design.panorama
  let h = mm(pano.skyline-height) + edge
  let x0 = spine-x - spine-offset(vol-no)
  if pano.skyline == "procedural" {
    if x0 > 0mm {
      place(bottom + left, box(width: x0, height: h, clip: true, place(bottom + right, skyline(spine-x, h, seed: pano.skyline-seed + 1))))
    }
    place(bottom + left, dx: x0, skyline(calc.max(panorama-width, total-w - x0), h, seed: pano.skyline-seed))
  } else if pano.skyline != "" {
    place(bottom + left, image("/" + pano.skyline, width: total-w, height: h, fit: "cover"))
  }
}

#let spine-slice() = {
  let overlap = mm(design.panorama.overlap)
  let x0 = spine-x - overlap
  let w = spine + 2 * overlap
  place(top + left, dx: x0, dy: 0pt, box(width: w, height: total-h, clip: true, {
    place(top + left, dx: -(spine-offset(vol-no) - overlap), dy: edge, box(
      width: panorama-width,
      height: panel-h,
      panorama(),
    ))
  }))
}

// ---------------------------------------------------------------- front
// The picture fades into the paper, and its subject (white in the cutout mask)
// reaches over the frame. Typst has no masks, so this is an SVG in mm;
// its links are relative to this file. Masked pictures with negative coordinates
// are drawn in the wrong place, so the canvas has a margin that is clipped off.
#let front-art(f) = {
  let n(x) = str(calc.round(x, digits: 3))
  let margin = 120
  let pw = panel-w / 1mm + 2 * margin
  let ph = panel-h / 1mm + 2 * margin
  let (x, y) = (margin + f.art-inset-x, margin + f.art-inset-top)
  let w = panel-w / 1mm - 2 * f.art-inset-x
  let h = f.art-height
  context {
    let natural = measure(image("/" + vol.front-art))
    let scale = calc.max(w / natural.width.mm(), h / natural.height.mm()) * vol.at("front-zoom", default: 1.0)
    let (iw, ih) = (natural.width.mm() * scale, natural.height.mm() * scale)
    let focus = vol.at("front-focus", default: (0.5, 0.0))
    let shift = vol.at("front-shift", default: (0, 0))
    let ix = x - (iw - w) * focus.at(0) + shift.at(0)
    let iy = y - (ih - h) * focus.at(1) + shift.at(1)
    let place-image(path) = (
      "<image href=\"../" + path + "\" x=\"" + n(ix) + "\" y=\"" + n(iy) + "\" width=\"" + n(iw) + "\" height=\"" + n(ih) + "\" preserveAspectRatio=\"none\"/>"
    )
    let picture = place-image(vol.front-art)
    let cutout = vol.at("front-cutout", default: "")
    let svg = (
      "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"" + n(pw) + "mm\" height=\"" + n(ph) + "mm\" viewBox=\"0 0 " + n(pw) + " " + n(ph) + "\"><defs>",
      "<linearGradient id=\"g\" gradientUnits=\"userSpaceOnUse\" x1=\"0\" x2=\"0\" y1=\"" + n(y + h * (1 - f.fade)) + "\" y2=\"" + n(y + h) + "\">",
      // eased, a straight ramp shows its start as an edge
      ..((0, 1), (0.2, 0.9), (0.5, 0.5), (0.8, 0.1), (1, 0)).map(((o, a)) => "<stop offset=\"" + str(o) + "\" stop-color=\"#fff\" stop-opacity=\"" + str(a) + "\"/>"),
      "</linearGradient>",
      "<mask id=\"fade\" maskUnits=\"userSpaceOnUse\" x=\"0\" y=\"0\" width=\"" + n(pw) + "\" height=\"" + n(ph) + "\"><rect width=\"" + n(pw) + "\" height=\"" + n(ph) + "\" fill=\"url(#g)\"/></mask>",
      "<clipPath id=\"frame\"><rect x=\"" + n(x) + "\" y=\"" + n(y) + "\" width=\"" + n(w) + "\" height=\"" + n(h) + "\"/></clipPath>",
      if cutout != "" { "<mask id=\"subject\" maskUnits=\"userSpaceOnUse\" x=\"0\" y=\"0\" width=\"" + n(pw) + "\" height=\"" + n(ph) + "\">" + place-image(cutout) + "</mask>" },
      "</defs><g mask=\"url(#fade)\"><g clip-path=\"url(#frame)\">" + picture + "</g>",
      if cutout != "" { "<g mask=\"url(#subject)\">" + picture + "</g>" },
      "</g></svg>",
    ).filter(s => s != none).join()
    place(top + left, dx: front-x, dy: edge, box(width: panel-w, height: panel-h, clip: true, place(
      top + left,
      dx: -mm(margin),
      dy: -mm(margin),
      image(bytes(svg), format: "svg", width: mm(pw), height: mm(ph)),
    )))
  }
  for e in vol.at("front-extras", default: ()) {
    place(top + left, dx: front-x + mm(e.x), dy: edge + mm(e.y), rotate(e.at("rotate", default: 0) * 1deg, image("/" + e.image, width: mm(e.width))))
  }
}

#let accent = rgb(design.accent-color)

#let front() = {
  let f = design.front
  if vol.front-art == "" {
    place(top + left, dx: front-x + mm(f.art-inset-x), dy: edge + mm(f.art-inset-top), art("", width: panel-w - 2 * mm(f.art-inset-x), height: mm(f.art-height), label: "front " + str(vol-no)))
  } else {
    front-art(f)
  }
  let line-at(bottom-y, body) = place(top + left, dx: front-x, dy: edge + panel-h - mm(bottom-y), box(width: panel-w, align(center, body)))
  let small(size, fill, body) = text(font: f.author-font, weight: f.author-weight, size: mm(size), tracking: f.author-tracking * 1em, fill: fill, upper(body))
  context {
    let title = upper(vol.title)
    let max-w = panel-w * f.title-max-width
    let probe = measure(text(font: f.title-font, size: mm(f.title-size), title))
    let size = if probe.width > max-w { mm(f.title-size) * (max-w / probe.width) } else { mm(f.title-size) }
    line-at(f.title-bottom, text(font: f.title-font, size: size, fill: rgb(f.title-color), title))
    line-at(f.author-bottom, small(f.author-size, rgb(f.title-color), cfg.book.author))
    line-at(f.series-bottom, {
      small(f.series-size, rgb(f.title-color), cfg.book.title)
      h(0.9em)
      small(f.series-size, accent, "Book " + roman(vol-no))
    })
  }
}

// ---------------------------------------------------------------- back
// The emblem in the accent colour; the files are black.
#let emblem(path, height) = {
  if path.ends-with(".svg") {
    let svg = read("/" + path)
    image(bytes(svg.replace("<svg ", "<svg fill=\"" + design.accent-color + "\" ", count: 1).replace(regex("#000000|#000\\b|\\bblack\\b"), design.accent-color)), format: "svg", height: height)
  } else {
    image("/" + path, height: height)
  }
}

#let dossier(width) = {
  let d = vol.at("dossier", default: none)
  if d == none { return }
  let label(body) = text(font: "Archivo", weight: 400, size: 5.4pt, tracking: 0.1em, upper(body))
  let bar = box(width: 24mm, height: 2.6mm, baseline: 0.4mm, fill: rgb(design.back.text-color))
  let value(body) = if body == "redacted" { bar } else { text(size: 10pt, body) }
  let rows = (
    ("File", "BB-" + roman(vol-no) + " / " + str(vol.arcs.at(0)) + "–" + str(vol.arcs.at(1))),
    ("Subject", d.subject),
    ("Classification", d.classification),
    ("Disposition", d.disposition),
  )
  box(width: width, fill: rgb(design.paper-color), stroke: 0.7pt + rgb(design.back.text-color), {
    block(width: 100%, below: 0pt, fill: rgb(design.back.text-color), inset: (x: 2.5mm, y: 1.4mm), {
      set text(fill: rgb(design.paper-color))
      label("Parahuman Response Team")
      h(1fr)
      label("Case file")
    })
    block(width: 100%, inset: (x: 2.5mm, y: 2mm), {
      set align(left)
      grid(columns: (auto, 1fr), column-gutter: 4mm, row-gutter: 1.9mm, align: (left + horizon, left + horizon), ..rows.map(((k, v)) => (label(k), value(v))).flatten())
    })
  })
}

#let back() = {
  let b = design.back
  let x = back-x + mm(b.art-inset-x)
  let w = panel-w - 2 * mm(b.art-inset-x)
  let art-h = mm(b.art-height)
  place(top + left, dx: x, dy: edge + mm(b.art-inset-top), box(width: w, height: art-h, clip: true, art(
    vol.back-art,
    width: w,
    height: art-h,
    focus: vol.at("back-focus", default: (0.5, 0.5)),
    zoom: vol.at("back-zoom", default: 1.0),
    label: "back " + str(vol-no),
  )))
  set par(justify: false, leading: 0.6em)
  set text(font: b.text-font, size: b.text-size * 1pt, fill: rgb(b.text-color), hyphenate: false)
  let text-w = panel-w - 2 * mm(b.text-inset-x)
  place(top + left, dx: back-x + mm(b.text-inset-x), dy: edge + mm(b.art-inset-top) + art-h + mm(b.symbol-gap), box(width: text-w)[
    #set align(center)
    #let symbol = vol.at("symbol", default: cfg.book.symbol)
    #if symbol != "" { emblem(symbol, mm(b.symbol-size)) }
    #v(0.5em)
    #vol.at("blurb", default: cfg.book.blurb)
  ])
  let imprint = if show-dossier { dossier(mm(b.dossier-width)) } else {
    set text(font: b.imprint-font, weight: b.imprint-weight, size: mm(b.imprint-size), tracking: b.imprint-tracking * 1em, bottom-edge: "baseline")
    set par(leading: 0.95em)
    upper[
      #text(fill: accent)[Book #roman(vol-no)] #h(0.6em) Arcs #vol.arcs.at(0)–#vol.arcs.at(1) \
      #cfg.book.author
    ]
  }
  place(bottom + left, dx: back-x + mm(b.text-inset-x), dy: -edge - mm(b.imprint-bottom), box(width: text-w, align(center, imprint)))
}

// ---------------------------------------------------------------- guides
#let guides() = {
  let s = 0.3pt + red
  let v-line(x) = place(top + left, dx: x, line(start: (0pt, 0pt), end: (0pt, total-h), stroke: s))
  let h-line(y) = place(top + left, dy: y, line(start: (0pt, 0pt), end: (total-w, 0pt), stroke: s))
  for x in (edge, spine-x, front-x, total-w - edge) { v-line(x) }
  let s3 = (paint: green, thickness: 0.3pt, dash: "dashed")
  for x in (spine-x - groove, front-x + groove) { place(top + left, dx: x, line(start: (0pt, 0pt), end: (0pt, total-h), stroke: s3)) }
  for y in (edge, total-h - edge) { h-line(y) }
  let s2 = 0.3pt + blue
  for x in (bleed, total-w - bleed) { place(top + left, dx: x, line(start: (0pt, 0pt), end: (0pt, total-h), stroke: s2)) }
  for y in (bleed, total-h - bleed) { place(top + left, dy: y, line(start: (0pt, 0pt), end: (total-w, 0pt), stroke: s2)) }
}

// ---------------------------------------------------------------- page
#place(top + left, background(total-w, total-h))
#skyline-band()
#back()
#front()
#spine-slice()
#if show-guides { guides() }
