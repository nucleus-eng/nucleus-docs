# Nucleus Protocols typst template

Typst template for the lab-ready protocol and bill of materials PDFs that `scripts/build-protocols.py` generates (see issue #10), and for the exported pages under `docs/modules/reporter-degfp/`. Text is set verbatim. Front matter, contents, captions and link addresses sit in a left column; every paragraph has an address (`2.1.3`) and every line is numbered. It prints in black and one dark green.

Vendored from [`nucleus-eng/devnote-typst-template`](https://github.com/nucleus-eng/devnote-typst-template) at commit `8838b0d` (2026-12-23) plus its open pull request #21, MIT (see `LICENSE`; originally Curvenote's `bnext` template). It lives in this repo so the pipeline owns it and pins it, rather than fetching a moving `main` branch. The upstream repo has no tags.

## Options

Set in the `exports:` block of the intermediate markdown (or of a page).

| Option | Type | Effect |
| --- | --- | --- |
| `record` | string | Label at the left of the page header, for example `Nucleus Protocol` or `Nucleus BOM`. Upstream default: `Nucleus DevNote`. |
| `checklist` | boolean | Every list marker is an empty checkbox, so each step can be ticked off at the bench. Set it for protocols. |
| `version`, `number` | string | Upstream options: a revision printed in the header, and a DevNote number. Not used here. |

`scripts/build-protocols.py` sets `record: Nucleus Protocol` and `checklist: true` on protocol PDFs, and `record: Nucleus BOM` on BOM PDFs. The four `docs/modules/reporter-degfp/` pages set the same options in their own `exports:` block.

## Changes from upstream

These are in [`nucleus-eng/devnote-typst-template#21`](https://github.com/nucleus-eng/devnote-typst-template/pull/21), not yet merged. When it merges, replace `layout.typ`, `template.typ` and `template.yml` with upstream's and keep the identity edits to `template.yml` below.

1. `record` option (header label).
2. `checklist` option (checkbox markers).
3. A page with no headings prints no empty "Contents" label (a BOM has none).
4. List items are set as paragraphs, so each step has an address and numbered lines. Typst lays a list out as a grid, and plain list text is not a paragraph, so upstream numbers none of it.
5. A paragraph address is placed from the page margin, so an indented step does not print over the line numbers.

`template.yml` also drops the `thumbnail` and makes `authors` optional (protocol pages have none). Those two edits are not in the PR.

## What prints from the site config

The PDF takes `date`, `keywords` and `license` from the project and site config (`myst.yml`, `site.yml`) when the build runs inside this repo. At present that gives a build date, the site keywords and `CERN-OHL-P-2.0` on page 1, and the license and source-code statements on the last page.

## Fonts

[B612](https://github.com/polarsys/b612) if installed, otherwise TeX Gyre Heros, Liberation Sans, Noto Sans or DejaVu Sans. Line numbers and the header use TeX Gyre Cursor, Liberation Mono, Noto Sans Mono or DejaVu Sans Mono. No fonts are bundled. CI installs `fonts-noto-core`.

## Pinned dependency

`@preview/pubmatter:0.2.2`. Do not downgrade to `0.2.0`: it panics under typst >=0.8 (`The author or authors must be a array...`) because its `load` function does string-based `type()` comparisons that newer typst removed.
