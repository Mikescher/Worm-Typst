// Procedural night skyline: dark buildings with randomly lit windows.
// Deterministic for a given seed, so every volume draws the same panorama.

#let lcg(state) = calc.rem(state * 1103515245 + 12345, 2147483648)

// One row of buildings. Returns content of the given size, anchored bottom-left.
#let building-row(width, height, seed, fill, min-w, max-w, min-h, max-h, lit, window-colors, tall-chance) = {
  let s = seed
  let x = 0mm
  let items = ()
  while x < width {
    s = lcg(s)
    let w = min-w + (max-w - min-w) * (calc.rem(s, 1000) / 1000)
    s = lcg(s)
    let r = calc.rem(s, 1000) / 1000
    s = lcg(s)
    let tall = calc.rem(s, 1000) / 1000 < tall-chance
    let h = if tall { max-h * (0.85 + 0.15 * r) } else { min-h + (max-h * 0.7 - min-h) * r }
    let y0 = height - h
    items.push(place(top + left, dx: x, dy: y0, rect(width: w, height: h, fill: fill, stroke: none)))
    // roof details
    s = lcg(s)
    let roof = calc.rem(s, 10)
    if roof == 0 {
      items.push(place(top + left, dx: x + w / 2 - 0.15mm, dy: y0 - h * 0.18, rect(width: 0.3mm, height: h * 0.18, fill: fill)))
    } else if roof == 1 {
      items.push(place(top + left, dx: x + w * 0.2, dy: y0 - 1.2mm, rect(width: w * 0.6, height: 1.2mm, fill: fill)))
    } else if roof == 2 and tall {
      items.push(place(top + left, dx: x + w * 0.3, dy: y0 - 2.5mm, polygon(
        fill: fill,
        (0mm, 2.5mm),
        (w * 0.4, 2.5mm),
        (w * 0.2, 0mm),
      )))
    }
    // windows
    let cw = 0.7mm
    let ch = 0.95mm
    let cols = calc.floor((w - 0.6mm) / cw)
    let rows = calc.floor((h - 1.5mm) / ch)
    let pad-x = (w - cols * cw) / 2
    s = lcg(s)
    let building-lit = lit * (0.4 + 1.2 * calc.rem(s, 1000) / 1000)
    for row in range(rows) {
      for col in range(cols) {
        s = lcg(s)
        if calc.rem(s, 1000) / 1000 < building-lit {
          s = lcg(s)
          let color = window-colors.at(calc.rem(s, window-colors.len()))
          items.push(place(top + left, dx: x + pad-x + col * cw + 0.2mm, dy: y0 + 1.0mm + row * ch, rect(
            width: cw - 0.3mm,
            height: ch - 0.45mm,
            fill: color,
            stroke: none,
          )))
        }
      }
    }
    s = lcg(s)
    x += w + (if calc.rem(s, 4) == 0 { 0.6mm } else { 0mm })
  }
  box(width: width, height: height, clip: false, items.join())
}

#let skyline(width, height, seed: 7) = box(width: width, height: height, {
  let warm = (rgb("#f6c445"), rgb("#ffd97a"), rgb("#f2a93b"), rgb("#ffe9b0"), rgb("#bfe3ff"))
  let dim = (rgb("#8a7a4a"), rgb("#6f6a55"), rgb("#9a8a55"))
  // far row: taller, lighter, few lights
  place(bottom + left, building-row(width, height, seed + 101, rgb("#5d6170"), 2mm, 5mm, height * 0.35, height, 0.10, dim, 0.12))
  // near row: darker, more lights
  place(bottom + left, building-row(width, height * 0.72, seed, rgb("#1b1c22"), 2.5mm, 6.5mm, height * 0.2, height * 0.72, 0.30, warm, 0.10))
})
