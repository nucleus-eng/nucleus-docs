"""Pin the default scope of check-links.py.

The PR gate and the weekly sweep used to pass `docs/` explicitly, so LICENSE.md
and about/ were never read and a dead OpenMTA link survived in both. The scope
now lives in `default_paths`, and these tests fail if it narrows again.
"""

import importlib.util
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "check-links.py"

_spec = importlib.util.spec_from_file_location("check_links", SCRIPT)
check_links = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_links)

default_paths = check_links.default_paths


def test_synthetic_list_keeps_content_and_drops_unchecked_prefixes():
    tracked = [
        "LICENSE.md",
        "about/license.md",
        "docs/modules/x/spec.md",
        "templates/module-template/spec-functional.md",
        "styles/tests/glossary.md",
        "scripts/check-links.py",
        "myst.yml",
        "brand-new-dir/page.md",
    ]
    assert default_paths(tracked) == [
        "LICENSE.md",
        "about/license.md",
        "brand-new-dir/page.md",
        "docs/modules/x/spec.md",
    ]


def test_every_tracked_markdown_file_is_in_scope_or_in_a_named_exclusion():
    out = subprocess.run(
        ["git", "ls-files", "*.md"], capture_output=True, text=True, check=True
    ).stdout.split()
    in_scope = set(default_paths())
    for path in out:
        assert path in in_scope or path.startswith(check_links.UNCHECKED_PREFIXES), path


def test_the_files_that_carried_the_dead_openmta_link_are_in_scope():
    in_scope = set(default_paths())
    assert {"LICENSE.md", "about/license.md"} <= in_scope
