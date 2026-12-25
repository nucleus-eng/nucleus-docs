// Nucleus DevNote layout.
//
// Vendored from nucleus-eng/devnote-typst-template at 8838b0d (2026-12-23). MIT; see LICENSE.
// Changes made here are marked `LOCAL`. Keep them when syncing from upstream:
//   1. `record`: the header label, so a protocol or a BOM is not headed "Nucleus DevNote".
//   2. `checklist`: every list marker is an empty checkbox, so a protocol can be ticked off at the bench.
//   3. A page with no headings prints no empty "Contents" label.
//   4. List items are set as paragraphs, so each step has an address and numbered lines.
//   5. A paragraph address is placed from the page margin, so an indented step does not print over the line numbers.
//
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
#let flat(c) = if type(c) == str { c } else if c.has("text") { flat(c.text) } else if c.has("children") { c.children.map(flat).join("") } else if c.has("body") { flat(c.body) } else if c.has("child") { flat(c.child) } else if c == [ ] { " " } else { "" }

#let devnote(
  frontmatter: (),
  version: none, // archive revision this PDF was built from, e.g. a git hash
  number: none, // DevNote number, e.g. "003"
  record: none, // LOCAL: header label; replaces "Nucleus DevNote" / "Nucleus DN <number>", e.g. "Nucleus Protocol"
  checklist: false, // LOCAL: print every list marker as an empty checkbox, so a protocol can be ticked off at the bench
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
      for h in taken {
        if at < h.bottom and at + tall > h.top {
          // Move up if there is free room above, otherwise below it.
          let up = h.top - tall
          let free = up >= y and taken.all(z => up >= z.bottom or up + tall <= z.top)
          at = if free { up } else { h.bottom }
        }
      }
      notes.push((at: at, tall: tall, note: note))
      y = at + tall + 3pt
    }
    // Notes that ran past the foot of the page move back up, last one first.
    let limit = bottom
    for n in notes.rev() {
      let at = calc.min(n.at, limit - n.tall)
      place(top + left, dx: ml, dy: at, n.note)
      limit = at - 3pt
    }
  }

  set page(paper: paper-size, foreground: margin-notes, margin: (left: ml + left-col, right: mr, top: 0.95in, bottom: 0.75in),
    header: context wide({
      set text(font: mono, size: 5.9pt)
      // LOCAL: `record` replaces the fixed label.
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
      if license != none { parts.push(upper(license.id)) }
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
  // LOCAL: a plain-text list item is not a paragraph, so it would carry no address and no line numbers.
  // Lay the list out here instead, with each item's text set as a paragraph, so it is numbered like the rest.
  show list: it => {
    let mark = if checklist { box(width: 0.7em, height: 0.7em, stroke: 0.6pt + ink, radius: 1pt, inset: 0pt) } else [–]
    let step(body) = if body.has("children") and body.children.any(c => c.func() in (parbreak, list, enum)) { body } else { par(body) }
    grid(columns: (1.3em, 1fr), row-gutter: if it.tight { 0.62em } else { 0.95em },
      ..it.children.map(c => (mark, step(c.body))).flatten())
  }
  // LOCAL: the marker is an empty checkbox for a checklist.
  set list(indent: 0pt, marker: if checklist { box(width: 0.7em, height: 0.7em, stroke: 0.6pt + ink, radius: 1pt, inset: 0pt) } else [–], body-indent: if checklist { 0.6em } else { 0.5em })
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
  show table: it => {
    // A dozen or more columns only fit the main column in small type with tight cells.
    set text(size: 5.3pt) if it.columns.len() >= 12
    set table(inset: (x: 1.2pt, y: 3pt)) if it.columns.len() >= 12
    show regex("[ACGTUNacgtun]{12,}"): m => text(hyphenate: false, m.text.clusters().chunks(6).map(c => c.join()).join("\u{200b}"))
    it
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
  // LOCAL: no headings, no "Contents" label.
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
  let corresponding = fm.authors.filter(a => "email" in a).at(0, default: none)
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
    if license != none {
      items.push(note-style({ micro[Open access]; linebreak(); pubmatter.show-copyright(if license.id in ("CC-BY-4.0", "CERN-OHL-P-2.0") { fm + ("open-access": true) } else { fm }) }))
    }
    if license != none and license.id == "CERN-OHL-P-2.0" {
      items.push(note-style({ micro[Open source]; linebreak()
        [The materials and processes described in this article are distributed under the terms of the #link("https://gitlab.com/ohwr/project/cernohl/-/wikis/uploads/98ff9662c7ce4252ec91104118c2af8e/cern_ohl_p_v2.pdf", "CERN Open Hardware License Permissive 2.0"), which enables reusers to make and convey any component or device that apply the information made explicitly available under this license, so long as all notices are retained.] }))
    }
    if github != none {
      items.push(note-style({ micro[Data availability]; linebreak(); [Source code available:]; linebreak(); link(github, github) }))
    }
    if items.len() > 0 {
      v(18pt)
      plain.update(true)
      block(breakable: false, wide(grid(columns: (side, gap, 1fr), [], [],
        {
          line(length: 100%, stroke: 0.4pt + linenumber-grey); v(5pt)
          grid(columns: (1fr,) * items.len(), column-gutter: 12pt, ..items)
        })))
      plain.update(false)
    }
  }
  let front = block(width: side, {
    set par(leading: 0.45em, spacing: 0.9em)
    authors-block; parbreak()
    if fm.at("date", default: none) != none { aside(fm.date.display("[day padding:none] [month repr:long] [year]")); parbreak() }
    if fm.at("doi", default: none) != none { aside[doi:#fm.doi]; parbreak() }
    let kws = fm.at("keywords", default: ())
    if kws.len() > 0 { aside(kws.join(", ")); parbreak() }
    // The licence is stated up front in one line, linked to the Nucleus licence scheme;
    // the longer statements close the note.
    if license != none {
      aside[License: #link("https://docs.nucleus.engineering/license", license.id)]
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

  // Every body paragraph is numbered (section.paragraph), and every line is
  // numbered continuously through the note so any claim can be cited as "line 47".
  let para = counter("para")
  show heading.where(level: 1): it => { para.update(0); it }
  show heading.where(level: 2): it => { para.update(0); it }
  show par: it => context {
    if quiet.get() { return it }
    para.step()
    pad(left: -28pt, grid(columns: (28pt, 1fr),
      pad(top: 1pt, context {
        let h = counter(heading).get()
        let n = para.get().first()
        let split = query(heading.where(level: 2)).any(s => counter(heading).at(s.location()).first() == h.at(0))
        let address = if h.len() >= 2 and h.at(1) > 0 { str(h.at(0)) + "." + str(h.at(1)) + "." + str(n) } else if split { str(h.at(0)) + ".0." + str(n) } else { str(h.at(0)) + "." + str(n) }
        // Right-aligned and out of flow, so a longer address grows leftwards into the margin
        // instead of running into the line numbers.
        // LOCAL: line numbers sit at the page margin, so the address must too, however far the paragraph is indented.
        let indent = here().position().x + 28pt - (ml + left-col)
        place(top + right, dx: -22pt - indent, text(size: 6.5pt, address))
      }),
      {
        set par.line(numbering: n => text(font: mono, size: 5.5pt, fill: linenumber-grey, number-width: "tabular")[#n],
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
  std.image(src, ..args)
}
