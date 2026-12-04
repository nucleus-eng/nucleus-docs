"""Tests for the "Used in" column of scripts/build-materials-reference.py.

Each "Used in" entry MUST be a link to the protocol page, labeled with the
page's frontmatter title (issue #161). The fallback cases below are the ones
that make the check able to fail: a title-less page and a missing page each
have an asserted, reported behavior.
"""

import importlib.util
from pathlib import Path

from bom_common import frontmatter_title, index_materials, norm_key


def _load():
    path = Path(__file__).resolve().parent.parent / "build-materials-reference.py"
    spec = importlib.util.spec_from_file_location("build_materials_reference", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bmr = _load()

BOM = (
    "| Name | Manufacturer | Part # | Link |\n"
    "| --- | --- | --- | --- |\n"
    "| Tris base | Sigma | T1503 | https://x.com/t1503 |\n"
)


def _page(root: Path, slug: str, frontmatter: str) -> Path:
    d = root / "processes" / slug
    d.mkdir(parents=True)
    page = d / "main.md"
    page.write_text(frontmatter + BOM, encoding="utf-8")
    return page


def _entry(root: Path) -> dict:
    index, _ = index_materials(root)
    return index[(norm_key("Sigma"), norm_key("T1503"))]


def test_frontmatter_title_unquotes_and_handles_absence(tmp_path):
    quoted = _page(tmp_path, "a", '---\ntitle: "Anneal: Duplex"\n---\n\n')
    bare = _page(tmp_path, "b", "---\ntitle: Plain Title\n---\n\n")
    none = _page(tmp_path, "c", "---\nstatus: draft\n---\n\n")
    no_fm = _page(tmp_path, "d", "")
    assert frontmatter_title(quoted) == "Anneal: Duplex"
    assert frontmatter_title(bare) == "Plain Title"
    assert frontmatter_title(none) == ""
    assert frontmatter_title(no_fm) == ""
    assert frontmatter_title(tmp_path / "missing.md") == ""


def test_used_in_links_use_frontmatter_title_not_slug(tmp_path):
    _page(tmp_path, "make-thing", '---\ntitle: "Make a Thing"\n---\n\n')
    _page(tmp_path, "other-thing", "---\ntitle: Another Thing\n---\n\n")
    fallbacks = []
    cell = bmr.used_in_cell(_entry(tmp_path), fallbacks)
    assert "[Make a Thing](" in cell
    assert "[Another Thing](" in cell
    assert "make-thing]" not in cell
    assert cell.count(".md)") == 2
    assert ".html" not in cell
    assert fallbacks == []


def test_page_without_title_links_with_slug_and_is_reported(tmp_path):
    _page(tmp_path, "no-title", "---\nstatus: draft\n---\n\n")
    fallbacks = []
    cell = bmr.used_in_cell(_entry(tmp_path), fallbacks)
    assert cell.startswith("[no-title](")
    assert cell.endswith("no-title/main.md)")
    assert fallbacks == [("no-title", "no frontmatter title")]


def test_missing_page_is_plain_slug_and_is_reported(tmp_path):
    page = _page(tmp_path, "gone", "---\ntitle: Gone\n---\n\n")
    entry = _entry(tmp_path)
    page.unlink()
    fallbacks = []
    cell = bmr.used_in_cell(entry, fallbacks)
    assert cell == "gone"
    assert fallbacks == [("gone", "no page")]


def test_table_cell_survives_a_pipe_in_the_title(tmp_path):
    _page(tmp_path, "pipey", '---\ntitle: "A | B"\n---\n\n')
    index, _ = index_materials(tmp_path)
    table = bmr.build_table(index)
    assert "[A \\| B](" in table
