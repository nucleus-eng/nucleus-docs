"""Page-level PDF exports in build-protocols.py.

A page that names its own PDF in its frontmatter is rendered server-side. Its
output must sit under `generated/`, which is gitignored; a PDF anywhere else can
be committed and then deployed in place of a fresh build.
"""

import importlib.util
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SCRIPT = ROOT / "scripts" / "build-protocols.py"

# The script imports its sibling module (bom_common) from scripts/.
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("build_protocols", SCRIPT)
build_protocols = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_protocols)

PAGE = """---
title: "Protocol"
exports:
  - format: typst
    template: ../../../templates/typst/nucleus-protocols
    output: generated/module-protocol-cells-degfp.pdf
    record: Nucleus Protocol
    line_numbers: true
---

# Overview
"""


def test_reads_the_output_of_a_typst_export():
    assert build_protocols.page_export_outputs(PAGE) == ["generated/module-protocol-cells-degfp.pdf"]


def test_reads_every_output_of_several_exports():
    text = PAGE.replace(
        "    line_numbers: true\n",
        "    line_numbers: true\n  - format: typst\n    output: 'generated/second.pdf'\n",
    )
    assert build_protocols.page_export_outputs(text) == [
        "generated/module-protocol-cells-degfp.pdf",
        "generated/second.pdf",
    ]


def test_ignores_an_output_outside_exports():
    text = "---\ntitle: x\nother:\n  output: not-an-export.pdf\n---\n\nbody\n"
    assert build_protocols.page_export_outputs(text) == []


def test_ignores_a_key_after_the_exports_block():
    text = PAGE.replace("---\n\n# Overview", "downloads:\n  - output: later.pdf\n---\n\n# Overview")
    assert build_protocols.page_export_outputs(text) == ["generated/module-protocol-cells-degfp.pdf"]


def test_a_page_without_frontmatter_has_no_outputs():
    assert build_protocols.page_export_outputs("# Overview\n") == []


@pytest.fixture
def at_root():
    old = Path.cwd()
    os.chdir(ROOT)
    yield
    os.chdir(old)


def test_an_output_under_generated_is_allowed(at_root):
    page = Path("docs/modules/reporter-degfp/protocol-cells.md")
    assert build_protocols.export_outputs_outside_generated(page, ["generated/x.pdf"]) == []


def test_an_output_beside_the_page_is_refused(at_root):
    page = Path("docs/modules/reporter-degfp/protocol-cells.md")
    assert build_protocols.export_outputs_outside_generated(page, ["x.pdf", "generated/y.pdf"]) == ["x.pdf"]


def test_finds_the_reporter_degfp_pages(at_root):
    found = {p.name: outs for p, outs in build_protocols.find_page_exports(["docs/modules/reporter-degfp"])}
    assert set(found) == {"bom-cells.md", "bom-cytosol.md", "protocol-cells.md", "protocol-cytosol.md"}
    assert all(o.startswith("generated/") for outs in found.values() for o in outs)


def test_skips_the_generated_intermediates(at_root):
    pages = [p for p, _ in build_protocols.find_page_exports(None)]
    assert pages
    assert not any("generated" in p.parts for p in pages)
