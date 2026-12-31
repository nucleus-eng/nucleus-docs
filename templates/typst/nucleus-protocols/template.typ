#import "layout.typ": *

[-IMPORTS-]

#let tableStyle = (auto-vlines: false)
// Keep a figure or table on one page
#let breakableDefault = false
#let gutter = 0pt
// Set MyST's tables with Typst's own table, which keeps rules and text aligned
// and needs no package. These shadow the tablex names MyST's generated code calls.
#let cellx = table.cell
#let tablex(columns: 1, header-rows: 0, repeat-header: false, ..args) = {
  let cells = args.pos()
  let n = if type(columns) == int { columns } else { columns.len() }
  table(columns: columns, align: left,
    stroke: (x, y) => (top: if y <= header-rows { 0.8pt }, bottom: 0.5pt),
    table.header(repeat: repeat-header, ..cells.slice(0, n * header-rows)),
    ..cells.slice(n * header-rows))
}
// MyST tab sets have no paper equivalent: print each tab in turn under its own label
#let tabSet(body) = body
// A tab can hold more than a page, so it may split; its label stays with what follows.
#let tabItem(body, heading: none) = block(width: 100%, {
  if heading != none { block(sticky: true, pad(left: gutter, text(weight: "bold", heading))) }
  body
})

#show: devnote.with(
[# if options.version #]
  version: "[-options.version-]",
[# endif #]
[# if options.number #]
  number: "[-options.number-]",
[# endif #]
[# if options.record #]
  record: "[-options.record-]",
[# endif #]
[# if options.line_numbers #]
  line-numbers: true,
[# endif #]
  frontmatter: (
    title: "[-doc.title-]",
  [# if parts.abstract #]
    abstract: [
  [-parts.abstract-]
    ],
  [# endif #]
  [# if doc.subtitle #]
    subtitle: "[-doc.subtitle-]",
  [# endif #]
  [# if doc.short_title #]
    short-title: "[-doc.short_title-]",
  [# endif #]
  [# if doc.open_access !== undefined #]
    open-access: [-doc.open_access-],
  [# endif #]
  [# if doc.github !== undefined #]
    github: "[-doc.github-]",
  [# endif #]
  [# if doc.doi #]
    doi: "[-doc.doi-]",
  [# endif #]
  [# if doc.date #]
    date: datetime(
      year: [-doc.date.year-],
      month: [-doc.date.month-],
      day: [-doc.date.day-],
    ),
  [# endif #]
  [# if doc.keywords #]
    keywords: (
      [#- for keyword in doc.keywords -#]"[-keyword-]",[#- endfor -#]
    ),
  [# endif #]
    authors: (
  [# for author in doc.authors #]
      (
        name: "[-author.name-]",
  [# if author.orcid #]
        orcid: "[-author.orcid-]",
  [# endif #]
  [# if author.email #]
        email: "[-author.email-]",
  [# endif #]
  [# if author.corresponding #]
        corresponding: true,
  [# endif #]
  [# if author.affiliations #]
        affiliations: ([#- for aff in author.affiliations -#]"[-aff.index-]"[#- if not loop.last -#],[#- endif -#][#- endfor -#]),
  [# endif #]
      ),
  [# endfor #]
    ),
    affiliations: (
  [# for aff in doc.affiliations #]
      (
        id: "[-aff.index-]",
        name: "[-aff.name-]",
      ),
  [# endfor #]
    ),
  [# if doc.license.content #]
    license: (id: "[-doc.license.content.id-]", name: "[-doc.license.content.name-]", url: "[-doc.license.content.url-]"),
  [# endif #]
  ),
  [# if doc.first_page #]
  page-start: [-doc.first_page-]
  [# endif #]
)

// This may be moved below the first paragraph to start columns later
// #set page(columns: 2, margin: (x: 1.5cm, y: 2cm),)

[-CONTENT-]

[# if doc.bibtex #]
#bibliography("[-doc.bibtex-]", title: [References], style: "ieee")
[# endif #]
