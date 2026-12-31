// Nucleus DevNote layout.
//
// Principles: sets the author's text verbatim; every element earns its place;
// prints in black plus one dark green that stays legible in greyscale.
// Apparatus (numbers, links, captions, front matter) lives in a left column,
// the author's text in the right.
#import "@preview/pubmatter:0.2.2"

#let ink = black
#let accent = rgb("#0a6645") // outbound links and the theme colour
#let sans = ("B612", "TeX Gyre Heros", "Liberation Sans", "Noto Sans", "DejaVu Sans", "Helvetica", "Arial")
#let mono = ("TeX Gyre Cursor", "Liberation Mono", "Noto Sans Mono", "DejaVu Sans Mono", "Courier New", "Courier")
#let linenumber-grey = rgb("#777777")

#let micro(t) = text(size: 5.6pt, weight: "bold", tracking: 0.14em, upper(t))
#let side = 1.6in // width of the left column
#let gap = 0.25in
#let ml = 0.6in
#let mr = 0.75in

// The plain text of a piece of content.
#let flat(c) = if type(c) == str { c } else if c.has("text") { flat(c.text) } else if c.has("children") { ("", ..c.children.map(flat)).join("") } else if c.has("body") { flat(c.body) } else if c.has("child") { flat(c.child) } else if c == [ ] { " " } else { "" }

#let devnote(
  frontmatter: (),
  version: none, // archive revision this PDF was built from, e.g. a git hash
  number: none, // DevNote number, e.g. "003"
  record: none, // label at the left of the header, e.g. "Nucleus Protocol"; replaces "Nucleus DevNote" and "Nucleus DN <number>"
  line-numbers: false, // number every line, for marking up a draft
  paper-size: "us-letter",
  page-start: none,
  body,
) = {
  let fm = pubmatter.load(frontmatter)
  let title = fm.title
  let short-title = frontmatter.at("short-title", default: title)
  let subtitle = frontmatter.at("subtitle", default: none)
  let abstracts = fm.at("abstracts", default: none)
  let abstract = if abstracts != none and abstracts.len() > 0 { abstracts.at(0).content } else { none }
  let license = fm.at("license", default: none)
  // In a CERN-OHL-P note the designs are CERN-OHL-P and the text, figures and data are CC-BY, so it names both.
  let two-licenses = license != none and "CERN-OHL-P" in license.id
  let github = frontmatter.at("github", default: fm.at("github", default: none))
  let left-col = side + gap
  let wide(it) = pad(left: -left-col, it)
  let aside(t) = text(size: 7.3pt, t)

  set document(title: title, author: fm.authors.map(a => a.name))
  if page-start != none { counter(page).update(page-start) }
  state("THEME").update((color: accent, font: sans.at(0)))

  // Narrow enough to clear the paragraph numbers in the same column.
  let note-width = 0.8in
  let margin-notes = context {
    let bottom = page.height - 0.75in
    let number = here().page()
    let marks = query(<margin-link>).filter(m => m.location().page() == number)
      .sorted(key: m => m.location().position().y.pt())
    let heads = query(heading).filter(h => h.location().page() == number and h.level <= 2)
      .map(h => (top: h.location().position().y - 6pt, bottom: h.location().position().y + if h.level == 1 { 18pt } else { 12pt }))
    // Figure and table captions share the left column, so notes keep clear of them too.
    let captions = query(figure).filter(f => f.location().page() == number and f.caption != none).map(f => {
      let top = f.location().position().y
      (top: top - 7pt, bottom: top + measure(block(width: side, f.caption)).height + 3pt)
    })
    let taken = (heads + captions).sorted(key: z => z.top.pt())
    let seen = ()
    let clash(at, tall) = taken.find(z => at < z.bottom and at + tall > z.top)
    let y = 0pt
    let notes = ()
    for m in marks {
      if m.value in seen { continue }
      seen.push(m.value)
      let address = m.value.replace(regex("^https?://"), "").replace(regex("[?&](srsltid|utm_[a-z]+)=[^&#]*"), "")
        .replace(regex("[/_=&?.%-]|[^/_=&?.%-]{14}"), c => c.text + "\u{200b}")
      let note = block(width: note-width, {
        set par(leading: 0.35em, justify: false)
        text(font: sans, size: 6pt, fill: accent, hyphenate: false, address)
      })
      let tall = measure(note).height
      let at = calc.max(m.location().position().y - 7pt, y)
      let hit = clash(at, tall)
      while hit != none {
        // Move up if there is free room above, otherwise below it.
        let up = hit.top - tall
        at = if up >= y and clash(up, tall) == none { up } else { hit.bottom }
        hit = clash(at, tall)
      }
      notes.push((at: at, tall: tall, note: note))
      y = at + tall + 3pt
    }
    // Notes that ran past the foot of the page move back up, last one first, still clear of
    // headings and captions. When a page cites more addresses than its margin can hold,
    // the ones left without room are not printed.
    let top-edge = 0.9in
    let limit = bottom
    for n in notes.rev() {
      let at = calc.min(n.at, limit - n.tall)
      let hit = clash(at, n.tall)
      while hit != none {
        at = hit.top - n.tall
        hit = clash(at, n.tall)
      }
      if at < top-edge { break }
      place(top + left, dx: ml, dy: at, n.note)
      limit = at - 3pt
    }
  }

  set page(paper: paper-size, foreground: margin-notes, margin: (left: ml + left-col, right: mr, top: 0.95in, bottom: 0.75in),
    header: context wide({
      set text(font: mono, size: 5.9pt)
      let label = if record != none { record } else if number != none [Nucleus DN #number] else [Nucleus DevNote]
      grid(columns: (left-col, 1fr, auto), column-gutter: 1em,
        upper(label),
        if counter(page).get().first() > 1 { upper(short-title) },
        align(right, upper[#if version != none [#version #h(1.2em)]#counter(page).display() \/ #counter(page).final().first()]))
    }),
    footer-descent: 8pt,
    footer: context wide({
      set text(font: mono, size: 5.6pt, tracking: 0.04em)
      let parts = ()
      if fm.at("doi", default: none) != none { parts.push(upper[doi.org/#fm.doi]) }
      if license != none { parts.push(if two-licenses [CC-BY-4.0 AND CERN-OHL-P-2.0] else { upper(license.id) }) }
      parts.join(h(1em))
    }))
  set text(font: sans, size: 9.3pt, fill: ink, lang: "en")
  set par(leading: 0.62em, spacing: 0.95em)

  // Outbound links: set in the accent colour, with the address printed in the
  // left margin beside the line that cites it, so a printout still shows where it points.
  // A link gets no note when its text already is the address or a DOI, or when it
  // points at a file inside the site. A page's notes are laid out together (see
  // `foreground` above), so they never print over each other.
  let plain = state("plain-links", false)
  let printed(it) = {
    let t = lower(flat(it.body)).trim()
    let host = lower(it.dest).replace(regex("^https?://(www\\.)?"), "").split("/").first()
    t.starts-with(regex("(https?://|www\\.|doi:|10\\.\\d)")) or t.starts-with(regex("[a-z0-9-]+(\\.[a-z0-9-]+)+/")) or t.trim("/").replace("www.", "") == host
  }
  // Typst 0.14 stops with "expected link ancestor in logical tree" when a paragraph set in a grid,
  // as every numbered paragraph is, holds nothing but a link. An empty space after the link avoids it.
  show link: it => { it; h(0pt) }
  show link: it => {
    if type(it.dest) != str { return text(weight: "bold", it) }
    if it.dest.contains("\\") { return link(it.dest.replace("\\", ""), it.body) }
    text(fill: accent, it)
    if it.dest.starts-with(regex("https?://")) and not printed(it) {
      context if not plain.get() [#metadata(it.dest)<margin-link>]
    }
  }
  show ref: set text(weight: "bold")

  // Headings: level 1 is a black bar, level 2 a bold line, level 3 a bold italic run.
  set heading(numbering: "1.1")
  show heading: it => {
    let num = if it.numbering != none { counter(heading).display() }
    if it.level == 1 {
      block(above: 20pt, below: 9pt, sticky: true, width: 100%, wide({
        set par(leading: 0.4em)
        set par.line(numbering: none)
        block(fill: ink, width: 100%, inset: (x: 5pt, y: 4.5pt), grid(columns: (side - 5pt, gap, 1fr),
          text(font: mono, size: 9pt, fill: white, weight: "bold", num), [],
          text(size: 11pt, weight: "bold", fill: white, it.body)))
      }))
    } else if it.level == 2 {
      block(above: 16pt, below: 7pt, sticky: true, width: 100%, wide({
        set par(leading: 0.4em)
        set par.line(numbering: none)
        grid(columns: (side, gap, 1fr),
          text(font: mono, size: 8pt, weight: "bold", num), [],
          text(size: 10pt, weight: "bold", it.body))
      }))
    } else {
      block(above: 11pt, below: 5pt, sticky: true, text(weight: "bold", style: "italic", it.body))
    }
  }
  // An item written `- [ ]` starts with a ☐ (☑ for `- [x]`), which the `typst-fallbacks` plugin puts there,
  // because MyST's exporter drops the brackets. It is drawn here as a box to tick at the bench.
  let task = regex("^\\s*[☐☑]\\s*")
  let checkbox(done) = box(width: 0.7em, height: 0.7em, stroke: 0.6pt + ink, radius: 1pt, inset: 0pt, if done {
    place(line(start: (0.13em, 0.36em), end: (0.29em, 0.53em), stroke: 0.8pt + ink))
    place(line(start: (0.29em, 0.53em), end: (0.58em, 0.17em), stroke: 0.8pt + ink))
  })
  let mark(body) = { let m = flat(body).match(task); if m != none { checkbox(m.text.contains("☑")) } }
  // Typst lays a list out as a grid, and the text of a plain list item is not a paragraph, so it would
  // carry no address. Lay lists out here, bulleted and numbered, with the text of each item set as a
  // paragraph. A nested list, or anything after a paragraph break, follows that text as it is.
  let step(body) = {
    if not body.has("children") { return par(body) }
    let kids = body.children
    let cut = kids.position(c => c.func() in (parbreak, list.item, enum.item, list, enum))
    if cut == none { return par(body) }
    let text = kids.slice(0, cut).join()
    if text != none and flat(text).trim() != "" { par(text) } else { text }
    kids.slice(cut).join()
  }
  let steps(it, markers, bodies, ..columns) = grid(..columns, row-gutter: if it.tight { 0.62em } else { 0.95em },
    ..markers.zip(bodies).flatten())
  show list: it => steps(it, it.children.map(c => { let m = mark(c.body); if m != none { m } else [–] }),
    it.children.map(c => if mark(c.body) == none { step(c.body) } else { show task: none; step(c.body) }),
    columns: (1.3em, 1fr))
  show enum: it => {
    let n = if it.start == auto { 1 } else { it.start } - 1
    let markers = ()
    for c in it.children {
      n = if type(c.at("number", default: auto)) == int { c.number } else { n + 1 }
      markers.push(align(right, numbering(it.numbering, n)))
    }
    // A numbered step keeps its number, and its box stands before the text.
    steps(it, markers, it.children.map(c => { let m = mark(c.body); if m == none { step(c.body) } else { show task: m + h(0.5em); step(c.body) } }),
      columns: (auto, 1fr), column-gutter: 0.5em)
  }
  set enum(indent: 0pt)
  set math.equation(numbering: "(1)")
  show math.equation: set block(spacing: 1em)
  show raw.where(block: true): it => {
    set text(size: 7pt)
    // A sequence on one long line needs places to wrap, or it runs off the page.
    show raw.line: line => if line.text.len() > 60 and line.text.match(regex("^[ACGTUNacgtun]+$")) != none {
      line.text.clusters().chunks(10).map(c => c.join()).join("\u{200b}")
    } else { line }
    block(width: 100%, inset: (left: 8pt, y: 4pt), stroke: (left: 0.6pt + ink), it)
  }

  // Figures and tables: caption in the left column, content in the right.
  let quiet = state("quiet", false)
  show figure.caption: it => { set align(left); set par(leading: 0.45em, justify: false); plain.update(true); aside(it); plain.update(false) }
  set figure.caption(separator: [. ])
  set table(stroke: (x, y) => (bottom: 0.4pt + ink), inset: (x: 3pt, y: 3.8pt))
  show table: set text(size: 7.8pt, number-width: "tabular", hyphenate: true)
  // DNA and RNA sequences have no spaces, so give them places to wrap inside a cell.
  show table: it => context {
    // Eleven or more columns only fit the main column in small type with tight cells.
    set text(size: 5.3pt) if it.columns.len() >= 11
    set table(inset: (x: 1.2pt, y: 3pt)) if it.columns.len() >= 11
    show regex("[ACGTUNacgtun]{12,}"): m => text(hyphenate: false, m.text.clusters().chunks(6).map(c => c.join()).join("\u{200b}"))
    // Catalogue numbers and the like: let a long one wrap after a slash or before a bracket.
    // Web addresses don't match; Typst already wraps those.
    show regex("[A-Z0-9][A-Za-z0-9]*([/(][0-9][A-Za-z0-9)]*)+"): m => if m.text.len() >= 12 { m.text.replace("/", "/\u{200b}").replace("(", "\u{200b}(") } else { m }
    // Text in a cell is not a paragraph of the note, so it gets no address and no line numbers.
    // Its links stay clickable but print no address in the margin: a materials table has one in
    // every row, and the column fills up with them.
    let before = (quiet.get(), plain.get())
    quiet.update(true)
    plain.update(true)
    it
    quiet.update(before.at(0))
    plain.update(before.at(1))
  }
  // A figure stays on one page, unless it is too tall to fit on one.
  show figure: it => {
    // MyST's callout boxes make every block unbreakable, which would pile a long
    // table up at the foot of the page. The block below decides for itself.
    set block(breakable: true)
    layout(size => {
    // A figure with nothing to draw (an interactive viewer) puts its caption and notice in the main column.
    let empty = measure(block(width: size.width, it.body)).height < 1pt
    let body = wide(grid(columns: (side, gap, 1fr),
      align: (left + top, left, if it.kind == "table" or empty { left } else { center }),
      ..if empty { ([], [], it.caption) } else { (it.caption, [], it.body) }))
    let tall = measure(block(width: size.width, body)).height > size.height
    block(above: 15pt, below: 15pt, width: 100%, breakable: tall, {
      quiet.update(true)
      body
      quiet.update(false)
    })
    })
  }

  // Title
  wide({
    line(length: 100%, stroke: 0.6pt + ink)
    v(6pt)
    block(below: 0pt, { set text(size: 22pt, weight: "bold"); set par(leading: 0.5em); title })
    if subtitle != none { block(above: 11pt, below: 0pt, { set text(size: 12pt); set par(leading: 0.5em); subtitle }) }
    v(14pt)
  })

  // Front matter, left column.
  let toc(w) = context if query(heading.where(level: 1)).len() > 0 { block(width: w, {
    micro[Contents]; v(3pt)
    for h in query(heading.where(level: 1)) {
      block(above: 5pt, below: 5pt, link(h.location(), text(size: 7.3pt, weight: "regular",
        grid(columns: (12pt, 1fr, 10pt),
          strong(if h.numbering != none { str(counter(heading).at(h.location()).first()) }),
          h.body, align(right, str(h.location().page()))))))
    }
  }) }
  let many-affs = fm.affiliations.len() > 1
  let authors-block = {
    aside({
      fm.authors.map(a => {
        strong(a.name)
        if many-affs and "affiliations" in a { super(a.affiliations.map(x => str(x.index)).join(",")) }
      }).join(", ")
      linebreak()
      fm.affiliations.map(a => [#if many-affs [#super(str(a.index))]#a.name]).join(linebreak())
    })
  }
  // The first author marked `corresponding`, or the first with an email when none is marked.
  let reachable = fm.authors.filter(a => "email" in a)
  let corresponding = reachable.filter(a => a.at("corresponding", default: false)).at(0, default: reachable.at(0, default: none))
  let note-style(it) = {
    set text(size: 6.4pt)
    set par(leading: 0.45em, justify: false, spacing: 0.7em)
    it
  }
  // Short note stays beside the abstract; the licence and availability statements
  // are verbatim but long, so they close the document instead of stretching page 1.
  let notes = note-style({
    if corresponding != none {
      micro[Correspondence]; linebreak()
      corresponding.name; linebreak(); link("mailto:" + corresponding.email, corresponding.email); parbreak()
    }
  })
  let end-notes = {
    let items = ()
    let widths = () // the longer statement gets a wider column, so the statements end at about the same height
    // What each license covers, in the words of docs.nucleus.engineering/about/license. In a CERN-OHL-P note
    // the text, figures and data are CC-BY and the designs CERN-OHL-P. A CC-BY note is CC-BY throughout.
    // Names are printed whole: the last word of a group's name ("Working Group") means nothing alone.
    let names = fm.authors.map(a => a.name)
    let holder = if names.len() > 2 [#names.first() _et al._] else [#names.join(" & ").]
    let copyright = [© #if fm.at("date", default: none) != none { fm.date.display("[year]") } #holder]
    let ccby = link("https://creativecommons.org/licenses/by/4.0/")[#box[CC-BY-4.0]]
    let cern = link("https://spdx.org/licenses/CERN-OHL-P-2.0.html")[#box[CERN-OHL-P-2.0]]
    let more = link("https://docs.nucleus.engineering/license")[docs.nucleus.engineering/license]
    let statement(label, body) = note-style({ micro(label); linebreak(); body })
    if two-licenses {
      items.push(statement[Text, figures and data][#ccby: You can copy, share and adapt them, with credit and a note of any changes. #copyright])
      items.push(statement[Designs][#cern: You can make, use and modify the sequences, formulations, protocols and methods for any purpose, including commercially. If you share them, keep the license notices and note any changes.])
      widths = (1fr, 1.4fr, 1.1fr)
    } else if license != none and license.id == "CC-BY-4.0" {
      items.push(statement[All content][#ccby: You can copy, share and adapt it, with credit and a note of any changes. Making or using what it describes may require additional rights. #copyright])
    } else if license != none {
      items.push(statement[All content][#pubmatter.show-copyright(fm)])
    }
    if github != none {
      items.push(statement[Source files][Report a problem or suggest a fix: #link(github, github.replace(regex("^https?://"), ""))])
    }
    if items.len() > 0 {
      v(18pt)
      plain.update(true)
      block(breakable: false, wide(grid(columns: (side, gap, 1fr), [], [],
        {
          let title = if license == none [Source] else if github == none [License] else [License and source]
          grid(columns: (1fr, auto), align: bottom, text(size: 9.3pt, weight: "bold", title), if license != none { note-style[Details at: #more] })
          v(-5pt); line(length: 100%, stroke: 0.4pt + linenumber-grey); v(3pt)
          grid(columns: if widths == () { (1fr,) * items.len() } else { widths.slice(0, items.len()) }, column-gutter: 14pt, ..items)
        })))
      plain.update(false)
    }
  }
  let front = block(width: side, {
    set par(leading: 0.45em, spacing: 0.9em)
    authors-block; parbreak()
    if fm.at("date", default: none) != none { aside(fm.date.display("[day padding:none] [month repr:long] [year]")); parbreak() }
    if fm.at("doi", default: none) != none { aside[doi:#fm.doi]; parbreak() }
    // The licence is stated up front in one line, linked to the Nucleus licence scheme;
    // the longer statements close the note.
    if license != none {
      let page = "https://docs.nucleus.engineering/license"
      if two-licenses {
        aside[License: #link(page)[#box[CC-BY-4.0] and #box[CERN-OHL-P-2.0]]]
      } else { aside[License: #link(page, license.id)] }
      parbreak()
    }
    v(8pt)
    if abstract != none { toc(side); v(8pt) }
    notes
  })
  // Without an abstract the contents take its place beside the front matter.
  plain.update(true)
  wide(grid(columns: (side, gap, 1fr), front, [],
    if abstract != none { micro[Abstract]; parbreak(); abstract } else { toc(3.6in) }))
  plain.update(false)

  // Every body paragraph is numbered (section.paragraph), so any claim can be cited as "paragraph 4.2".
  // With `line-numbers`, the lines of each page are numbered too.
  let para = counter("para")
  show heading.where(level: 1): it => { para.update(0); it }
  show heading.where(level: 2): it => { para.update(0); it }
  show par: it => context {
    if quiet.get() { return it }
    // A paragraph of nothing but line breaks (`<br>` in the source) is spacing, not something to cite.
    let parts = if it.body.has("children") { it.body.children } else { (it.body,) }
    if parts.all(c => c.func() == linebreak or c == [ ]) { return it }
    para.step()
    pad(left: -28pt, grid(columns: (28pt, 1fr),
      pad(top: 1pt, context {
        let h = counter(heading).get()
        let n = para.get().first()
        let split = query(heading.where(level: 2)).any(s => counter(heading).at(s.location()).first() == h.at(0))
        let address = if h.len() >= 2 and h.at(1) > 0 { str(h.at(0)) + "." + str(h.at(1)) + "." + str(n) } else if split { str(h.at(0)) + ".0." + str(n) } else { str(h.at(0)) + "." + str(n) }
        // Right-aligned and out of flow, so a longer address grows leftwards into the margin
        // instead of running into the line numbers.
        // Line numbers sit at the page margin, so the address does too, however far the paragraph is indented.
        let indent = here().position().x + 28pt - (ml + left-col)
        place(top + right, dx: -22pt - indent, text(size: 6.5pt, address))
      }),
      {
        set par.line(numbering: if line-numbers { n => text(font: mono, size: 5.5pt, fill: linenumber-grey, number-width: "tabular")[#n] },
          number-clearance: 7pt, numbering-scope: "page")
        it.body
      }))
  }

  set bibliography(title: [References], style: "ieee")
  show bibliography: it => { plain.update(true); set text(7pt); set block(spacing: 0.9em); it; plain.update(false) }
  body
  end-notes
}

// A video cannot be drawn in a PDF, and Typst fails the whole build on one. Print a line in its place.
// MyST writes a video figure as `image("files/x.mp4")`, so this stands in for Typst's `image`.
#let image(src, ..args) = if type(src) == str and lower(src).match(regex("\.(mp4|webm|mov)$")) != none {
  text(size: 0.85em, style: "italic")[Video is not shown in this PDF. See the online version.]
} else {
  // On the web a figure can be set wider than the text (`:width: 200%`); in print it would run off the page.
  let named = args.named()
  let width = named.at("width", default: auto)
  if type(width) == ratio and width > 100% { named.width = 100% }
  std.image(src, ..args.pos(), ..named)
}
