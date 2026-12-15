// Functions used by the generated chapter files in content/chapters/.

#let layout-cfg = toml("/book.toml").layout

#let scenebreak() = {
  let mark = if layout-cfg.divider != "" {
    image("/" + layout-cfg.divider, width: eval(layout-cfg.divider-width))
  } else {
    text(size: 0.7em, baseline: -0.1em)[■]
  }
  block(width: 100%, above: 1.4em, below: 1.4em, sticky: false, align(center, mark))
}

#let centered(body) = align(center, body)

// level 1 = 30px in the web original
#let indented(level, body) = pad(left: level * 1.5em, {
  set par(first-line-indent: 0pt)
  body
})

// white text on the website (used to hide scene-break markers)
#let hidden(body) = hide(body)
