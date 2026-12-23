"""Tests for the {button} download-target pass in scripts/check-links.py.

lychee reads markdown and HTML links, so a MyST role like
{button}`Download <target.pdf>` never reached the checker (issue #241). These
tests pin the rule: a target is fine when a reader can obtain it, and a missing
target that no tracked recipe produces fails.

Every test builds a throwaway tree in tmp_path. None touches the network.
"""

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "check-links.py"
_spec = importlib.util.spec_from_file_location("check_links", SCRIPT)
cl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cl)

PAGE = "docs/processes/demo/main.md"
RECIPE = cl.GENERATOR_RECIPE


def _page(tmp_path, body):
    page = tmp_path / PAGE
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(body, encoding="utf-8")
    return page


def _judge(tmp_path, target, tracked=(PAGE, RECIPE)):
    page = tmp_path / PAGE
    return cl.judge_button_target(page, target, set(tracked), tmp_path)


def test_extracts_each_button_target_with_its_line():
    text = (
        "intro\n"
        "{button}`download <generated/demo-protocol.pdf>`\n"
        "{button}`Download Platemap Template <https://example.org/a b?x=1>`\n"
    )
    assert cl.extract_button_targets(text) == [
        (2, "generated/demo-protocol.pdf"),
        (3, "https://example.org/a b?x=1"),
    ]


def test_ignores_buttons_inside_a_plain_code_fence_but_not_a_directive_fence():
    text = (
        "```\n{button}`x <not-a-link.pdf>`\n```\n"
        "```{note}\n{button}`x <real.pdf>`\n```\n"
    )
    assert cl.extract_button_targets(text) == [(5, "real.pdf")]


def test_existing_file_passes(tmp_path):
    _page(tmp_path, "x")
    (tmp_path / "docs/processes/demo/sheet.xlsx").write_bytes(b"x")
    assert _judge(tmp_path, "sheet.xlsx") is None


def test_missing_file_is_reported(tmp_path):
    _page(tmp_path, "x")
    verdict = _judge(tmp_path, "sheet.xlsx")
    assert verdict == (cl.HARD_FAIL, "local file not found")


def test_missing_file_with_spaces_in_the_path_is_reported(tmp_path):
    _page(tmp_path, "x")
    verdict = _judge(tmp_path, "resources/Private & Shared/Manual.pdf")
    assert verdict[0] == cl.HARD_FAIL


def test_generated_target_with_tracked_recipe_is_accepted_on_a_clean_clone(tmp_path):
    _page(tmp_path, "x")
    assert _judge(tmp_path, "generated/demo-protocol.pdf") is None


def test_generated_target_without_a_tracked_recipe_is_reported(tmp_path):
    _page(tmp_path, "x")
    verdict = _judge(tmp_path, "generated/demo-protocol.pdf", tracked=(PAGE,))
    assert verdict[0] == cl.HARD_FAIL
    assert "recipe" in verdict[1]


def test_generated_typo_fails_once_the_generators_have_run(tmp_path):
    _page(tmp_path, "x")
    gen = tmp_path / "docs/processes/demo/generated"
    gen.mkdir()
    (gen / "demo-protocol.pdf").write_bytes(b"x")
    assert _judge(tmp_path, "generated/demo-protocol.pdf") is None
    verdict = _judge(tmp_path, "generated/demo-protocl.pdf")
    assert verdict[0] == cl.HARD_FAIL


def test_button_findings_reports_a_missing_target_and_counts_all(tmp_path, monkeypatch):
    _page(
        tmp_path,
        "{button}`a <generated/demo-protocol.pdf>`\n{button}`b <gone.xlsx>`\n",
    )
    monkeypatch.setattr(cl, "_tracked_files", lambda root: {PAGE, RECIPE})
    internal, external, count = cl.button_findings(
        [str(tmp_path / "docs")], offline_only=True, root=tmp_path
    )
    assert count == 2
    assert external == []
    assert [(f["url"], f["verdict"], f["line"]) for f in internal] == [
        ("gone.xlsx", cl.HARD_FAIL, 2)
    ]


def test_web_target_is_judged_by_the_network_classifier(tmp_path, monkeypatch):
    page = _page(tmp_path, "{button}`t <https://example.org/sheet>`\n")
    monkeypatch.setattr(cl, "_tracked_files", lambda root: {PAGE, RECIPE})
    report = {
        "error_map": {
            "probe.md": [
                {"url": "https://example.org/sheet", "status": {"code": 404}, "span": {"line": 1}}
            ]
        }
    }
    monkeypatch.setattr(cl, "_run_lychee", lambda args, offline: report)
    internal, external, count = cl.button_findings([str(page)], root=tmp_path)
    assert (internal, count) == ([], 1)
    assert external[0]["verdict"] == cl.HARD_FAIL
    assert external[0]["file"] == str(page) and external[0]["line"] == 1
