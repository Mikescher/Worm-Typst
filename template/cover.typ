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

#let design-white() = rgb(design.paper-color)

#let fade(height, from: top) = rect(
  width: 100%,
  height: height,
  stroke: none,
  fill: gradient.linear(
    design-white().transparentize(100%),
    design-white(),
    angle: if from == top { 90deg } else { 270deg },
  ),
)


// ---------------------------------------------------------------- panorama
// Everything that spans the spines, positioned in panorama coordinates
// (x = 0 is the left edge of volume 1's spine, y = 0 the top trim edge).
#let panorama() = {
  let pano = design.panorama
  let h = panel-h
  // skyline along the bottom of all spines
  if pano.skyline == "procedural" {
    place(bottom + left, dy: edge, skyline(panorama-width, mm(pano.skyline-height) + edge, seed: pano.skyline-seed))
  } else if pano.skyline != "" {
    place(bottom + left, dy: edge, image("/" + pano.skyline, width: panorama-width, height: mm(pano.skyline-height) + edge, fit: "cover"))
  }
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
#let front() = {
  let f = design.front
  let x = front-x + mm(f.art-inset-x)
  let w = panel-w - mm(f.art-inset-x) - mm(f.art-inset-x)
  let y = edge + mm(f.art-inset-top)
  let h = panel-h - mm(f.art-inset-top) - mm(f.art-inset-bottom)
  place(top + left, dx: x, dy: y, box(width: w, height: h, clip: true, {
    art(vol.front-art, width: w, height: h, focus: vol.at("front-focus", default: (0.5, 0.5)), zoom: vol.at("front-zoom", default: 1.0), label: "front " + str(vol-no))
    place(bottom, fade(h * f.fade))
  }))
  context {
    let title = upper(vol.title)
    let max-w = panel-w * f.title-max-width
    let probe = measure(text(font: f.title-font, size: mm(f.title-size), title))
    let size = if probe.width > max-w { mm(f.title-size) * (max-w / probe.width) } else { mm(f.title-size) }
    place(top + left, dx: front-x, dy: edge + panel-h - mm(f.title-bottom), box(width: panel-w, align(
      center,
      text(font: f.title-font, size: size, fill: rgb(f.title-color), title),
    )))
    place(top + left, dx: front-x, dy: edge + panel-h - mm(f.author-bottom), box(width: panel-w, align(
      center,
      text(
        font: f.author-font,
        weight: f.author-weight,
        size: mm(f.author-size),
        tracking: f.author-tracking * 1em,
        fill: rgb(f.title-color),
        upper(cfg.book.author),
      ),
    )))
  }
}

// ---------------------------------------------------------------- back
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
  let first = vol.arcs.at(0)
  let last = vol.arcs.at(1)
  set par(justify: false, leading: 0.55em)
  set text(font: b.text-font, size: b.text-size * 1pt, fill: rgb(b.text-color))
  let text-w = panel-w - 2 * mm(b.text-inset-x)
  place(top + left, dx: back-x + mm(b.text-inset-x), dy: edge + mm(b.art-inset-top) + art-h + mm(b.symbol-gap), box(width: text-w)[
    #set align(center)
    #let symbol = vol.at("symbol", default: cfg.book.symbol)
    #if symbol != "" { image("/" + symbol, height: mm(b.symbol-size)) }
    #v(0.6em)
    #vol.at("blurb", default: cfg.book.blurb)
  ])
  place(bottom + left, dx: back-x + mm(b.text-inset-x), dy: -edge - mm(b.imprint-bottom), box(width: text-w)[
    #set align(center)
    #set text(size: b.text-size * 1.12pt, bottom-edge: "baseline")
    Book #roman(vol-no) \
    Arcs #first–#last \
    By #cfg.book.author
  ])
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
#back()
#front()
#spine-slice()
#if show-guides { guides() }
