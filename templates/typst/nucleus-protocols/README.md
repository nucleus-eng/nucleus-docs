# Nucleus Protocols typst template

Typst template for the lab-ready protocol and bill of materials PDFs that `scripts/build-protocols.py` generates (see issue #10), and for the exported pages under `docs/modules/reporter-degfp/`. Text is set verbatim. Front matter, contents, captions and link addresses sit in a left column; every paragraph and step has an address (`2.1.3`). It prints in black and one dark green.

Vendored from [`nucleus-eng/devnote-typst-template`](https://github.com/nucleus-eng/devnote-typst-template) at commit `887d3d9` (2026-12-29), MIT (see `LICENSE`; originally Curvenote's `bnext` template). It lives in this repo so the pipeline owns it and pins it, rather than fetching a moving `main` branch. The upstream repo has no tags.

## Options

Set in the `exports:` block of the intermediate markdown (or of a page).

| Option | Type | Effect |
| --- | --- | --- |
| `record` | string | Label at the left of the page header, for example `Nucleus Protocol` or `Nucleus BOM`. Upstream default: `Nucleus DevNote`. |
| `line_numbers` | boolean | Number every line, for marking up a draft. Off by default. |
| `version`, `number` | string | Upstream options: a revision printed in the header, and a DevNote number. Not used here. |

`scripts/build-protocols.py` sets `record: Nucleus Protocol` on protocol PDFs, and `record: Nucleus BOM` on BOM PDFs. The four `docs/modules/reporter-degfp/` pages set the same option in their own `exports:` block.

## Checkboxes

A task list item (`- [ ]`) prints with a box to tick. An ordinary bullet, such as one in a hazard note, prints with a dash. MyST's Typst exporter drops the brackets, so `typst-tasks.mjs` marks each task item for the template. It is listed under `plugins:` in `myst.yml`. Without it, every step prints with a dash. The mark is a Typst-only node, so the website does not show it.

`typst-tasks.mjs` is the task-item part of the `typst-fallbacks` plugin in [`nucleus-eng/devnote-template`](https://github.com/nucleus-eng/devnote-template/tree/main/plugins/typst-fallbacks). Do not list the whole plugin here: it also rewrites card headers and footers, for every output, and this site uses cards.

## Keeping in step with upstream

`layout.typ` and `template.typ` are unedited copies. Change them upstream first, then copy them here and update the commit above. To check for drift, compare them with upstream: any difference means that upstream has moved on or that a copy was edited here.

```bash
for f in layout.typ template.typ; do
  curl -sSfL "https://raw.githubusercontent.com/nucleus-eng/devnote-typst-template/main/$f" | diff "templates/typst/nucleus-protocols/$f" - && echo "$f matches"
done
```

Only `template.yml` differs on purpose: it has its own title and description, no `thumbnail`, and optional `authors` (protocol pages have none).

## What prints from the site config

The PDF takes `date` and `license` from the project and site config (`myst.yml`, `site.yml`) when the build runs inside this repo. Page 1 prints the build date and, for a site license of `CERN-OHL-P-2.0`, both `CC-BY-4.0` and `CERN-OHL-P-2.0`. The last page says what each license covers and links to the source repository.

## Fonts

[B612](https://github.com/polarsys/b612) if installed, otherwise TeX Gyre Heros, Liberation Sans, Noto Sans or DejaVu Sans. Line numbers and the header use TeX Gyre Cursor, Liberation Mono, Noto Sans Mono or DejaVu Sans Mono. No fonts are bundled. CI installs `fonts-noto-core`.

## Pinned dependency

`@preview/pubmatter:0.2.2`. Do not downgrade to `0.2.0`: it panics under typst >=0.8 (`The author or authors must be a array...`) because its `load` function does string-based `type()` comparisons that newer typst removed.
