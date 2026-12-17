// Functions used by the generated chapter files in content/chapters/.

#let layout-cfg = toml("/book.toml").layout

#let scenebreak() = {
  let mark = if layout-cfg.divider != "" {
    image("/" + layout-cfg.divider, width: eval(layout-cfg.divider-width))
  } else {
    text(size: 0.7em, baseline: -0.1em)[■]
  }
  block(width: 100%, above: 1.4em, below: 1.4em, sticky: true, align(center, mark))
}

// The paragraph before a scene break: a short one stays with it, so that the divider
// is not the first thing on a page. A long one would leave too large a gap.
#let before-break(body) = context {
  let width = page.width - (page.margin.inside + page.margin.outside).length
  if measure(body, width: width).height < 7em.to-absolute() {
    block(sticky: true, spacing: par.spacing, body)
  } else {
    body
  }
}

// words set apart in two columns, row by row
#let word-columns(..words) = grid(columns: 2, column-gutter: 1.5em, row-gutter: 0.62em, ..words)

#let centered(body) = align(center, body)

// level 1 = 30px in the web original
#let indented(level, body) = pad(left: level * 1.5em, {
  set par(first-line-indent: 0pt)
  body
})

// white text on the website (used to hide scene-break markers)
#let hidden(body) = hide(body)
