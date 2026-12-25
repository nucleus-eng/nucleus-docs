#!/usr/bin/env python3
"""
build-protocols.py — generate lab-ready protocol PDFs, BOM PDFs, and materials
CSVs from process pages and module spec pages.

For each process page (a ``main.md`` / ``*-main.md`` under ``docs/processes/``
that contains a ``# Protocol`` heading), this script produces, in the page's
``generated/`` directory:

  - ``<slug>-protocol.pdf``  — a pure bench checklist: title + step headings +
    ``- [ ]`` items + a brief hazard note (if the page has one). All narrative
    prose, admonitions, tables, and figures are stripped.
  - ``<slug>-bom.pdf`` + ``<slug>-materials.csv`` — generated from the page's
    table labeled ``bom-<slug>`` (only if that table exists).

For each module spec page (a ``spec.md`` under ``docs/modules/``) that carries
a ``bom-<slug>`` table or a ``resources/<slug>-bom.csv``, the script produces
only the ``<slug>-bom.pdf`` + ``<slug>-materials.csv`` pair — module specs have
no ``# Protocol`` section, so there is no checklist to render.

A page that declares its own typst export (an ``exports:`` entry with an
``output:`` PDF in its frontmatter, as the ``docs/modules/reporter-degfp/``
protocol and BOM pages do) is rendered with MyST as it stands. Its ``output:``
must sit under ``generated/`` so the PDF is gitignored; any other location is an
error, because a PDF there could be committed and then deployed in place of a
fresh build.

``<slug>`` is the containing directory name. Generated artifacts are never
committed (``generated/`` is gitignored); they are rebuilt on every deploy so
they cannot drift from the source page. See issue #10 for the full design.

PDF rendering requires ``myst`` and ``typst`` on PATH. When they are absent the
script still performs extraction and writes the intermediate markdown + CSV, and
reports the skipped renders — useful for local testing of the extraction layer.

Usage:
    python3 scripts/build-protocols.py [docs/processes/... | docs/modules/...]
    python3 scripts/build-protocols.py                 # all processes + modules
    python3 scripts/build-protocols.py --extract-only   # skip PDF rendering
"""

import csv
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Optional, Tuple

# Shared BOM helpers (parse/normalize/index) — one definition across the
# generator, the label checker, the enricher, and the materials reference.
from bom_common import (  # noqa: E402  (sibling module, resolved via sys.path[0])
    TABLE_ROW_RE,
    csv_to_table_rows,
    extract_bom_table,
    table_to_csv,
)

# In-repo typst template (owned + version-pinned; see its README). The
# absolute path is written into each intermediate's `exports.template` so MyST
# resolves it regardless of the intermediate's location.
TYPST_TEMPLATE_DIR = Path("templates/typst/nucleus-protocols")
# Page-header labels (the template's `record` option) for each PDF kind.
PROTOCOL_RECORD = "Nucleus Protocol"
BOM_RECORD = "Nucleus BOM"

PROCESSES_ROOT = Path("docs/processes")
MODULES_ROOT = Path("docs/modules")

# A checklist item: optional leading indentation, "- [ ]" or "- [x]".
CHECKLIST_RE = re.compile(r"^\s*- \[[ xX]\]")
# Any ATX heading.
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
# Any directive fence (run of 3+ colons), possibly indented.
FENCE_RE = re.compile(r"^\s*(:{3,})")
# A directive open fence: (colon run, directive name, trailing title text).
ADMONITION_OPEN_RE = re.compile(r"^\s*(:{3,})\{([^}]+)\}\s*(.*?)\s*$")
# A standalone directive option line (e.g. ":class: dropdown", ":label: ...").
DIRECTIVE_OPTION_RE = re.compile(r"^\s*:[A-Za-z_][A-Za-z0-9_-]*:")
# (TABLE_ROW_RE / TABLE_SEP_RE imported from bom_common.)


def slug_from_page(path: Path) -> str:
    """The slug is the process's containing directory name (e.g. 'make-36pot')."""
    return path.parent.name


def split_frontmatter(text: str) -> Tuple[dict, str]:
    """Return (frontmatter dict, body). Only the fields we need are parsed."""
    fm: dict = {}
    if not text.startswith("---"):
        return fm, text
    end = text.find("\n---", 3)
    if end == -1:
        return fm, text
    block = text[3:end]
    body = text[end + 4:]
    for line in block.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            fm[key.strip()] = value.strip()
    return fm, body.lstrip("\n")


def page_title(fm: dict, fallback_slug: str) -> str:
    title = fm.get("title", "").strip().strip('"').strip("'")
    return title or fallback_slug


def has_protocol_section(body: str) -> bool:
    return any(
        HEADING_RE.match(line) and HEADING_RE.match(line).group(1) == "#"
        and HEADING_RE.match(line).group(2).strip().lower() == "protocol"
        for line in body.splitlines()
    )


def extract_section(body: str, heading_text: str) -> Optional[List[str]]:
    """Return the lines of the H1 section named `heading_text` (excluding the
    heading line itself), stopping at the next H1 or end of file. None if the
    section is absent."""
    lines = body.splitlines()
    start = None
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m and m.group(1) == "#" and m.group(2).strip().lower() == heading_text.lower():
            start = i + 1
            break
    if start is None:
        return None
    out = []
    for line in lines[start:]:
        m = HEADING_RE.match(line)
        if m and m.group(1) == "#":  # next H1 ends the section
            break
        out.append(line)
    return out


def strip_protocol_content(section_lines: List[str]) -> List[str]:
    """Keep sub-headings (##+), checklist items, and tables — these carry the
    procedure. Drop prose, directive options, and everything inside any :::{...}
    admonition (hints, figures, notes). Blank lines are preserved then
    normalized so kept tables stay attached to their steps."""
    out: List[str] = []
    admonition_stack: List[int] = []  # colon-run lengths of open admonitions

    for line in section_lines:
        stripped = line.rstrip("\n")

        # Track directive nesting (indent-tolerant) and drop their contents —
        # EXCEPT {table} directives, which we treat as transparent so their rows
        # are kept (tables are part of the procedure). {figure} and all other
        # admonitions (note/hint/danger/...) are stripped.
        fence = FENCE_RE.match(stripped)
        if fence:
            run = len(fence.group(1))
            m = ADMONITION_OPEN_RE.match(stripped)
            if m:
                directive = m.group(2).split()[0].lower()
                # A {table} at top level stays transparent (don't strip its rows);
                # one nested inside an already-stripped block is still dropped.
                if not (directive == "table" and not admonition_stack):
                    admonition_stack.append(run)
            elif admonition_stack and run == admonition_stack[-1]:
                admonition_stack.pop()
            # Fence lines themselves are never emitted.
            continue
        if admonition_stack:
            continue

        m = HEADING_RE.match(stripped)
        if m and m.group(1) != "#":  # keep step sub-headings, never another H1
            out.append(stripped)
            continue
        if CHECKLIST_RE.match(stripped) or TABLE_ROW_RE.match(stripped):
            out.append(stripped)
            continue
        if stripped.strip() == "":  # keep blanks for now; normalized below
            out.append("")
            continue
        # Drop everything else: prose, directive option lines.

    return _normalize_blanks(out)


def _normalize_blanks(lines: List[str]) -> List[str]:
    """Trim leading/trailing blanks, collapse blank runs to one, and guarantee a
    blank line before each heading and after each table block so Markdown parses
    the kept tables and lists correctly."""
    out: List[str] = []
    for line in lines:
        if line == "":
            if not out or out[-1] == "":
                continue
            out.append("")
            continue
        # Separate a table from whatever non-table content follows it.
        prev_is_table = bool(out) and bool(TABLE_ROW_RE.match(out[-1]))
        this_is_table = bool(TABLE_ROW_RE.match(line))
        needs_break = HEADING_RE.match(line) or (prev_is_table and not this_is_table)
        if needs_break and out and out[-1] != "":
            out.append("")
        out.append(line)
    while out and out[-1] == "":
        out.pop()
    return out


def extract_hazard_note(body: str) -> Optional[List[str]]:
    """Return the body lines of the admonition titled 'Hazardous Materials',
    or None if absent. Directive option lines (:class:, :icon:) are dropped."""
    lines = body.splitlines()
    for i, line in enumerate(lines):
        m = ADMONITION_OPEN_RE.match(line)
        if m and m.group(3).strip().lower() == "hazardous materials":
            run = len(m.group(1))
            out = []
            for line2 in lines[i + 1:]:
                fence = re.match(r"^(:{3,})\s*$", line2)
                if fence and len(fence.group(1)) == run:
                    break
                if DIRECTIVE_OPTION_RE.match(line2):
                    continue
                out.append(line2.rstrip("\n"))
            # Trim surrounding blanks.
            while out and out[0] == "":
                out.pop(0)
            while out and out[-1] == "":
                out.pop()
            return out
    return None


def strip_cross_references(text: str) -> str:
    """Neutralize MyST cross-reference roles ({ref}`x`, {numref}`x`, {eq}`x`)
    to a plain readable noun. Protocol steps often reference labels defined in
    stripped page sections (e.g. {ref}`comp-cytosol` -> the Composition table);
    standalone, those labels don't exist and typst errors. A lab-ready sheet
    doesn't need clickable cross-refs, so render the target's type as a word."""
    def repl(m):
        label = m.group(2).lower()
        if label.startswith("fig"):
            return "figure"
        if label.startswith(("tbl", "tab", "comp", "bom")):
            return "table"
        return "section"
    return re.sub(r"\{(?:ref|numref|eq)\}`([^`<]*?<)?([^`>]+)>?`", repl, text)


# A link to an anchor on the same page: [text](#label). Not an image.
ANCHOR_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(#[^)\s]+\)")


def strip_anchor_links(text: str) -> str:
    """Reduce a same-page link, `[text](#label)`, to its text.

    A step can point at a table or section on its own page, such as the route
    table in the Overview. The PDF holds only the protocol, so that label does
    not exist there and typst stops with "label does not exist". A lab-ready
    sheet does not need clickable cross-references, so keep the words and drop
    the link. Links to other pages are rewritten earlier, in absolutize_links."""
    return ANCHOR_LINK_RE.sub(r"\1", text)


SITE_CONFIG = Path("site.yml")

# An inline Markdown link that is not an image: (text, target).
LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")
# A target that already names a scheme: https:, mailto:, and so on.
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def site_url(config: Path = SITE_CONFIG) -> Optional[str]:
    """The published site's base URL, `site.url` in site.yml, or None.

    A line scan rather than a YAML parser: this script has no YAML dependency
    and needs one key."""
    if not config.is_file():
        return None
    in_site = False
    for line in config.read_text(encoding="utf-8").splitlines():
        if re.match(r"^site:\s*$", line):
            in_site = True
            continue
        if in_site:
            if line and not line[0].isspace():
                break
            m = re.match(r"^  url:\s*(\S+)\s*$", line)
            if m:
                return m.group(1).rstrip("/")
    return None


def absolutize_links(text: str, page: Path, base_url: Optional[str]) -> str:
    """Rewrite a page's relative links so they still work in a downloaded PDF.

    A relative link means nothing outside the site: `../assemble-base-cytosol/main.md`
    in a PDF points at a path on the reader's own disk (#277). A link to another
    page (.md or .ipynb) becomes the URL MyST publishes that page at: its path
    from the repo root, without the extension, under `base_url`. Any other
    relative target, such as a download, has no stable published URL, so the link
    is reduced to its text. So is every relative link when `base_url` is None.
    Absolute URLs, mailto: links and #anchors are left alone."""
    def repl(m):
        label, target = m.group(1), m.group(2)
        if SCHEME_RE.match(target) or target.startswith("#"):
            return m.group(0)
        path, _, anchor = target.partition("#")
        if path.startswith("/"):
            resolved = Path(path.lstrip("/"))
        else:
            resolved = Path(os.path.relpath(os.path.normpath(page.parent / path)))
        if (base_url is None or resolved.suffix not in (".md", ".ipynb")
                or resolved.as_posix().startswith("..")):
            return label
        url = f"{base_url}/{resolved.with_suffix('').as_posix()}"
        return f"[{label}]({url}{'#' + anchor if anchor else ''})"
    return LINK_RE.sub(repl, text)


def yaml_quote(value: str) -> str:
    """Double-quote a string for safe embedding as a YAML scalar, escaping
    backslashes and double quotes. Needed because page titles may contain a
    ':' (e.g. "Encapsulation: Phase Transfer"), which is invalid unquoted YAML
    and would otherwise silently corrupt the generated frontmatter — MyST then
    reports the whole block as missing its required keys."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def build_protocol_markdown(title: str, hazard: Optional[List[str]],
                            checklist: List[str], slug: str,
                            page: Optional[Path] = None,
                            base_url: Optional[str] = None) -> str:
    """Assemble the intermediate markdown that MyST renders to the protocol PDF.
    With `page`, its relative links are made absolute (see absolutize_links)."""
    def clean(lines: List[str]) -> str:
        text = "\n".join(lines)
        if page is not None:
            text = absolutize_links(text, page, base_url)
        return strip_anchor_links(strip_cross_references(text))

    fm = (
        "---\n"
        f"title: {yaml_quote(title)}\n"
        "exports:\n"
        "  - format: typst\n"
        f"    template: {TYPST_TEMPLATE_DIR.resolve()}\n"
        f"    output: {slug}-protocol.pdf\n"
        f"    record: {PROTOCOL_RECORD}\n"
        "    checklist: true\n"
        "---\n\n"
    )
    parts = [fm]
    if hazard:
        parts.append(":::{danger} Hazardous Materials\n")
        parts.append(clean(hazard) + "\n")
        parts.append(":::\n\n")
    parts.append(clean(checklist) + "\n")
    return "".join(parts)


def build_bom_markdown(title: str, bom_rows: List[str], slug: str) -> str:
    """Assemble the intermediate markdown that MyST renders to the BOM PDF."""
    fm = (
        "---\n"
        f"title: {yaml_quote(title + ' — Bill of Materials')}\n"
        "exports:\n"
        "  - format: typst\n"
        f"    template: {TYPST_TEMPLATE_DIR.resolve()}\n"
        f"    output: {slug}-bom.pdf\n"
        f"    record: {BOM_RECORD}\n"
        "---\n\n"
    )
    return fm + "\n".join(bom_rows) + "\n"


def resolve_bom_source(page: Path, body: str, slug: str) -> Tuple[Optional[List[str]], str]:
    """Resolve a process page's BOM from either of two accepted inputs (#108):

      - an inline table labeled ``bom-<slug>`` on the page, or
      - an uploaded ``resources/<slug>-bom.csv`` beside the page.

    Returns ``(table_rows, source)`` where source is ``"inline"``, ``"csv"``, or
    ``"none"``. If both inputs exist the inline table wins for rendering (it's
    what readers see on the page); enforcing that the two agree is the label
    checker's job, not the generator's. A malformed/empty CSV warns on stderr
    and yields no BOM rather than crashing the build."""
    inline = extract_bom_table(body, slug)
    csv_path = page.parent / "resources" / f"{slug}-bom.csv"
    if inline is not None:
        return inline, "inline"
    if csv_path.is_file():
        try:
            rows = csv_to_table_rows(csv_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, csv.Error) as exc:
            print(f"  ⚠️  {csv_path}: could not read BOM CSV ({exc}); skipping BOM.",
                  file=sys.stderr)
            return None, "none"
        if not rows:
            print(f"  ⚠️  {csv_path}: BOM CSV is empty; skipping BOM.",
                  file=sys.stderr)
            return None, "none"
        return rows, "csv"
    return None, "none"


def find_process_pages(args: Optional[List[str]]) -> List[Path]:
    """``args`` of ``None`` means "scan the default root"; ``[]`` means "scan
    nothing" (used when explicit args were all routed to the other root)."""
    if args is None:
        targets = [PROCESSES_ROOT]
    elif not args:
        return []
    else:
        targets = [Path(a) for a in args]
    pages: List[Path] = []
    for target in targets:
        if target.is_file() and target.suffix == ".md":
            pages.append(target)
            continue
        for pattern in ("**/main.md", "**/*-main.md"):
            pages.extend(target.glob(pattern))
    # Dedupe, keep only those with a Protocol section.
    seen = set()
    result = []
    for p in sorted(pages):
        if p in seen:
            continue
        seen.add(p)
        if has_protocol_section(split_frontmatter(p.read_text(encoding="utf-8"))[1]):
            result.append(p)
    return result


def find_module_bom_pages(args: Optional[List[str]]) -> List[Path]:
    """Module spec pages (``docs/modules/**/spec.md``) that carry a BOM source
    (an inline ``bom-<slug>`` table or a ``resources/<slug>-bom.csv``). These
    get a ``<slug>-bom.pdf`` + ``<slug>-materials.csv`` only — module specs have
    no ``# Protocol`` section to generate a checklist from. Same ``args``
    convention as ``find_process_pages``."""
    if args is None:
        targets = [MODULES_ROOT]
    elif not args:
        return []
    else:
        targets = [Path(a) for a in args]
    pages: List[Path] = []
    for target in targets:
        if target.is_file() and target.suffix == ".md":
            pages.append(target)
            continue
        pages.extend(target.glob("**/spec.md"))
    seen = set()
    result = []
    for p in sorted(pages):
        if p in seen:
            continue
        seen.add(p)
        slug = slug_from_page(p)
        _, body = split_frontmatter(p.read_text(encoding="utf-8"))
        bom_rows, _ = resolve_bom_source(p, body, slug)
        if bom_rows:
            result.append(p)
    return result


# An ``output: <file>.pdf`` line inside a page's ``exports:`` block.
EXPORT_OUTPUT_RE = re.compile(r"^\s+output:\s*[\"']?([^\"'\s#]+\.pdf)[\"']?\s*$")


def page_export_outputs(text: str) -> List[str]:
    """PDF paths named by ``output:`` under ``exports:`` in a page's frontmatter,
    as written (relative to the page). Reads only the lines it needs, so it does
    not depend on a YAML parser."""
    if not text.startswith("---"):
        return []
    end = text.find("\n---", 3)
    if end == -1:
        return []
    outputs: List[str] = []
    in_exports = False
    for line in text[3:end].splitlines():
        if re.match(r"^exports:\s*$", line):
            in_exports = True
        elif in_exports and line and not line[0].isspace() and not line.startswith("-"):
            in_exports = False  # the next top-level key
        elif in_exports:
            m = EXPORT_OUTPUT_RE.match(line)
            if m:
                outputs.append(m.group(1))
    return outputs


def find_page_exports(args: Optional[List[str]]) -> List[Tuple[Path, List[str]]]:
    """Pages that declare a PDF export in their own frontmatter, as
    ``(page, outputs)``. The intermediates in ``generated/`` carry the same
    block and are rendered by the process and module passes, so they are skipped.
    ``args`` follows the convention of ``find_process_pages``, but scans
    ``docs/`` by default."""
    if args is None:
        targets = [Path("docs")]
    elif not args:
        return []
    else:
        targets = [Path(a) for a in args]
    pages: List[Path] = []
    for target in targets:
        if target.is_file() and target.suffix == ".md":
            pages.append(target)
        else:
            pages.extend(target.glob("**/*.md"))
    result: List[Tuple[Path, List[str]]] = []
    seen = set()
    for page in sorted(pages):
        if page in seen or "generated" in page.parts:
            continue
        seen.add(page)
        outputs = page_export_outputs(page.read_text(encoding="utf-8"))
        if outputs:
            result.append((page, outputs))
    return result


def export_outputs_outside_generated(page: Path, outputs: List[str]) -> List[str]:
    """Outputs that would not land in a gitignored ``generated/`` directory."""
    bad = []
    for out in outputs:
        resolved = (page.parent / out).resolve()
        if "generated" not in resolved.relative_to(Path.cwd().resolve()).parent.parts:
            bad.append(out)
    return bad


def render_page_exports(jobs: List[Tuple[Path, List[str]]], attempts: int = 3) -> Tuple[List[Path], str]:
    """Render the page-level exports of ``jobs`` with one MyST call per attempt,
    so the project loads once. Retries only the pages whose PDFs are still
    missing (see ``render_pdf`` for why a cold first build can produce nothing).
    Returns (pages still failing, message)."""
    todo = list(jobs)
    last = "unknown error"
    for attempt in range(1, attempts + 1):
        for page, outs in todo:
            for out in outs:
                (page.parent / out).unlink(missing_ok=True)
        try:
            proc = subprocess.run(
                ["myst", "build", *[str(page) for page, _ in todo], "--pdf"],
                capture_output=True, text=True, timeout=180 * len(todo),
            )
        except subprocess.TimeoutExpired:
            last = f"timeout (attempt {attempt}/{attempts})"
            continue
        todo = [(page, outs) for page, outs in todo
                if not all((page.parent / out).exists() for out in outs)]
        if not todo:
            return [], "rendered"
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-15:]
        last = "\n".join(
            [f"exit {proc.returncode}, missing output (attempt {attempt}/{attempts})"]
            + [f"      {line}" for line in tail]
        )
    return [page for page, _ in todo], last


def route_args_by_root(args: List[str]) -> Tuple[List[str], List[str]]:
    """Split explicit path args between the process and module pipelines based
    on whether each falls under ``PROCESSES_ROOT`` or ``MODULES_ROOT``."""
    process_args: List[str] = []
    module_args: List[str] = []
    modules_root_resolved = MODULES_ROOT.resolve()
    for a in args:
        p = Path(a).resolve()
        if p == modules_root_resolved or modules_root_resolved in p.parents:
            module_args.append(a)
        else:
            process_args.append(a)
    return process_args, module_args


def render_pdf(intermediate_md: Path, attempts: int = 3) -> Tuple[bool, str]:
    """Render a PDF from an intermediate markdown file via MyST + typst.

    The first `myst build --pdf` in a cold checkout occasionally produces no PDF
    (intermittent, observed in CI — see issue #132), so retry up to `attempts`
    times. On final failure, surface myst/typst's exit code and stderr tail —
    the old code only checked `pdf.exists()` and discarded the captured output,
    leaving failures undiagnosable in CI."""
    pdf = intermediate_md.with_suffix(".pdf")
    last = "unknown error"
    for attempt in range(1, attempts + 1):
        if pdf.exists():
            pdf.unlink()
        try:
            proc = subprocess.run(
                ["myst", "build", intermediate_md.name, "--pdf"],
                cwd=intermediate_md.parent,
                capture_output=True, text=True, timeout=180,
            )
        except subprocess.TimeoutExpired:
            last = f"timeout after 180s (attempt {attempt}/{attempts})"
            continue
        if pdf.exists():
            return True, f"rendered {pdf.name}"
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-15:]
        last = "\n".join(
            [f"exit {proc.returncode}, no PDF (attempt {attempt}/{attempts})"]
            + [f"      {line}" for line in tail]
        )
    return False, f"render produced no PDF for {intermediate_md.name}: {last}"


def main() -> int:
    argv = sys.argv[1:]
    extract_only = "--extract-only" in argv
    args = [a for a in argv if not a.startswith("--")]

    if not PROCESSES_ROOT.exists():
        print(f"ERROR: '{PROCESSES_ROOT}' not found — run from the repo root.")
        return 1

    render_available = bool(shutil.which("myst") and shutil.which("typst"))
    if not render_available and not extract_only:
        print("ℹ️  myst/typst not on PATH — extracting only, skipping PDF renders.")

    if args:
        process_args, module_args = route_args_by_root(args)
    else:
        process_args, module_args = None, None
    pages = find_process_pages(process_args)
    module_pages = find_module_bom_pages(module_args)
    page_exports = find_page_exports(args if args else None)
    if not pages and not module_pages and not page_exports:
        print("No process pages with a '# Protocol' section, module BOM tables or page exports found.")
        return 0

    base_url = site_url()
    render_failures = 0
    for page in pages:
        slug = slug_from_page(page)
        text = page.read_text(encoding="utf-8")
        fm, body = split_frontmatter(text)
        title = page_title(fm, slug)

        section = extract_section(body, "Protocol")
        checklist = strip_protocol_content(section or [])

        # Skip stubs / under-construction pages: a Protocol section with no
        # checklist items would only yield an empty PDF.
        if not any(CHECKLIST_RE.match(line) for line in checklist):
            print(f"– {page}  (skipped: no protocol steps)")
            continue

        hazard = extract_hazard_note(body)
        bom_rows, bom_source = resolve_bom_source(page, body, slug)

        gen_dir = page.parent / "generated"
        gen_dir.mkdir(exist_ok=True)

        to_render = []  # intermediate .md files to render to PDF

        protocol_md = gen_dir / f"{slug}-protocol.md"
        protocol_md.write_text(
            build_protocol_markdown(title, hazard, checklist, slug,
                                    page=page, base_url=base_url),
            encoding="utf-8",
        )
        to_render.append(protocol_md)

        bom_note = ""
        if bom_rows:
            (gen_dir / f"{slug}-materials.csv").write_text(
                table_to_csv(bom_rows), encoding="utf-8"
            )
            bom_md = gen_dir / f"{slug}-bom.md"
            bom_md.write_text(
                build_bom_markdown(title, bom_rows, slug), encoding="utf-8"
            )
            to_render.append(bom_md)
            bom_note = f" + BOM/CSV (from {bom_source})"

        haz = " + hazard note" if hazard else ""
        print(f"✓ {page}  →  {slug}-protocol.md ({len(checklist)} lines){haz}{bom_note}")

        if render_available and not extract_only:
            for md in to_render:
                ok, msg = render_pdf(md)
                print(f"    {'✓' if ok else '✗'} {msg}")
                if not ok:
                    render_failures += 1

    for page in module_pages:
        slug = slug_from_page(page)
        text = page.read_text(encoding="utf-8")
        fm, body = split_frontmatter(text)
        title = page_title(fm, slug)

        bom_rows, bom_source = resolve_bom_source(page, body, slug)
        if not bom_rows:
            continue  # find_module_bom_pages already filtered; belt and suspenders

        gen_dir = page.parent / "generated"
        gen_dir.mkdir(exist_ok=True)

        (gen_dir / f"{slug}-materials.csv").write_text(
            table_to_csv(bom_rows), encoding="utf-8"
        )
        bom_md = gen_dir / f"{slug}-bom.md"
        bom_md.write_text(build_bom_markdown(title, bom_rows, slug), encoding="utf-8")

        print(f"✓ {page}  →  {slug}-bom.md (BOM only, from {bom_source})")

        if render_available and not extract_only:
            ok, msg = render_pdf(bom_md)
            print(f"    {'✓' if ok else '✗'} {msg}")
            if not ok:
                render_failures += 1

    export_jobs = []
    for page, outputs in page_exports:
        bad = export_outputs_outside_generated(page, outputs)
        if bad:
            print(f"✗ {page}  (export output not under generated/: {', '.join(bad)})")
            render_failures += 1
            continue
        print(f"✓ {page}  →  {', '.join(outputs)} (page export)")
        export_jobs.append((page, outputs))
    if export_jobs and render_available and not extract_only:
        failed, msg = render_page_exports(export_jobs)
        for page, _ in export_jobs:
            ok = page not in failed
            print(f"    {'✓' if ok else '✗'} {page.name}" + ("" if ok else f": {msg}"))
        render_failures += len(failed)

    print(f"\nProcessed {len(pages)} process page(s), {len(module_pages)} module BOM page(s), {len(page_exports)} page export(s).")
    if render_failures:
        print(f"❌ {render_failures} PDF render(s) failed.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
