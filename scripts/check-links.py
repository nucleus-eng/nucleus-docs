#!/usr/bin/env python3
"""
check-links.py — lychee wrapper that classifies link failures by what they
actually tell you about the link.

Two passes, both over the whole corpus:

  Pass A (internal)  lychee --offline. Relative and root-relative links only, no
                     network. Deterministic and fast (~20 ms for all of docs/).
                     A broken internal link 404s the deployed site, so any
                     failure here blocks unconditionally.

  Pass B (external)  Network check. Every failure is classified as either a HARD
                     FAIL (the link is wrong) or TOLERATED noise (our bot was
                     blocked, or the server hiccuped).

The classification axis is what the response says about the *link*, not which
vendor served it:

  * A 404/410, or a hostname that does not resolve, means the link is wrong.
    Deterministic and actionable — hard failure.
  * A 403/429/5xx/timeout/TLS error/HTTP-2 reset means the crawler was refused
    or the server had a bad moment. It says nothing about whether the link is
    valid, and it is not reproducible — tolerated, but reported.

This replaces an earlier per-domain allowlist keyed on the literal string
"HTTP/2 protocol error", which meant every newly crawler-hostile vendor turned
the PR gate red until someone landed a config change (issues #193, #199).

Blame partitioning: with --blame-changed, only hard failures in files the branch
modified affect the exit status. Pre-existing rot elsewhere is still found and
reported, but does not block a PR that did not cause it. The scheduled link-rot
sweep runs without the flag, so there every hard failure counts.

Scope: with no path arguments the script checks every tracked .md file except
the ones in UNCHECKED_PREFIXES (see default_paths). The scope used to be docs/
alone, so LICENSE.md and about/ were never read and a dead OpenMTA link sat in
both. Listing what to skip, not what to read, means a new top-level directory is
checked from its first commit.

Download buttons: lychee reads markdown and HTML links, and a MyST role such as
{button}`Download <target>` is neither, so those targets never reach either pass.
A separate extraction pass (button_findings) reads each role target. It asks
whether a reader can obtain the target, not whether the file is on disk now:

  * A local target passes when the file exists.
  * A local target under a generated/ directory also passes when its recipe is
    tracked (the citing page and scripts/build-protocols.py), because CI builds
    it from tracked inputs. Once the generators have run and that generated/
    directory holds files, the target must exist, so a typo still fails.
  * Any other missing local target is a hard failure.
  * A web target goes through the same network classification as any web link.

Usage:
    python3 scripts/check-links.py                    # both passes, default scope
    python3 scripts/check-links.py docs/ templates/   # both passes, given paths
    python3 scripts/check-links.py <file.md>          # both passes, one file
    python3 scripts/check-links.py --offline-only     # Pass A alone (no network)
    python3 scripts/check-links.py --blame-changed origin/main docs/

Exit codes:
    0  no blocking failures (tolerated noise and non-blocking rot may be listed)
    1  blocking link failures found
    2  the check could not run (lychee missing, or unparsable output)
"""

import json
import pathlib
import re
import shutil
import socket
import subprocess
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from urllib.parse import unquote, urlsplit

LYCHEE_CONFIG = ".lychee.toml"

# Tracked .md files under these prefixes are not link-checked by default.
#   templates/    carries TODO placeholder links that are meant to be filled in
#   styles/tests/ holds Vale fixtures: prose written to trip a rule, not to be read
UNCHECKED_PREFIXES = ("templates/", "styles/tests/")

EXIT_OK = 0
EXIT_FAILURES = 1
EXIT_CANNOT_RUN = 2

# Status codes that mean the resource is gone — the link itself is wrong.
DEAD_CODES = {404, 410}

# Verdicts
HARD_FAIL = "hard_fail"
TOLERATED = "tolerated"
# Not a finding at all: a fragment lychee cannot see but MyST will generate.
IGNORE = "ignore"


class CannotRun(Exception):
    """lychee could not be run, or produced output we cannot interpret."""


def _run_lychee(args: list[str], offline: bool) -> dict:
    """Run lychee and return its parsed JSON report."""
    if not shutil.which("lychee"):
        raise CannotRun(
            "lychee is not installed. Run ./setup.sh or: brew install lychee"
        )

    cmd = ["lychee", "--config", LYCHEE_CONFIG, "--format", "json", "--no-progress"]
    if offline:
        cmd.append("--offline")
        # Fragment checking is worth having only on the internal pass: a remote
        # page's anchors are its owner's business, and checking them turns every
        # JS-rendered target into noise. Rejected fragments are re-tested against
        # MyST's slug rule in _fragment_verdict before anything is reported.
        cmd.append("--include-fragments=anchor-only")
    cmd += args

    result = subprocess.run(cmd, capture_output=True, text=True)

    # lychee appends free-text hints after the JSON document, so decode just the
    # first JSON value rather than depending on the exact hint wording.
    start = result.stdout.find("{")
    if start == -1:
        raise CannotRun(
            "lychee produced no JSON output.\n"
            f"exit={result.returncode}\n"
            f"stdout: {result.stdout[:500]}\n"
            f"stderr: {result.stderr[:500]}"
        )
    try:
        report, _ = json.JSONDecoder().raw_decode(result.stdout[start:])
    except json.JSONDecodeError as exc:
        raise CannotRun(
            f"could not parse lychee JSON output: {exc}\n"
            f"stdout: {result.stdout[:500]}"
        ) from exc
    return report


@lru_cache(maxsize=None)
def host_resolves(host: str) -> bool:
    """Whether a hostname resolves in DNS.

    lychee reports a mistyped hostname and a vendor closing the connection with
    the *same* code-less "Connection failed" error, so the JSON alone cannot
    tell "this domain does not exist" (a real authoring mistake) from "this
    server hung up on our crawler" (noise). Resolving the name settles it.
    """
    if not host:
        return False
    try:
        socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False
    except OSError:
        # Anything other than a resolution failure (e.g. no network at all) is
        # not evidence that the domain is dead — do not blame the link for it.
        return True
    return True


# --- MyST fragment resolution -------------------------------------------------
#
# lychee slugs headings the GitHub way; MyST does not, and the two disagree.
# GitHub deletes punctuation and then turns spaces into hyphens, so " / " leaves
# two spaces and becomes "--". MyST turns every non-alphanumeric into a hyphen
# and then collapses runs, so the same heading becomes "-". Any heading with
# spaced or doubled punctuation slugs differently under the two tools.
#
# The deployed site is built by MyST, so MyST is the authority. We ask lychee to
# check fragments because it is the only thing that checks them at all, then
# re-test every fragment it rejects against MyST's own rule and drop the ones
# MyST would have resolved. Without this, turning fragment checking on reports
# working links as broken — and "fixing" them would break the live site.

_INLINE_MD = [
    (re.compile(r"`+"), ""),                       # code spans
    (re.compile(r"\*\*|__"), ""),                  # bold
    (re.compile(r"\[([^\]]*)\]\([^)]*\)"), r"\1"),  # links -> text
    (re.compile(r"\{[a-z-]+\}"), ""),               # roles, e.g. {ref}
]


def myst_html_id(text: str) -> str:
    """Port of myst-common's normalizeLabel + createHtmlId.

    Mirrors myst-common/dist/utils.js. Keep the steps in this order — the
    collapse of repeated hyphens is what makes MyST disagree with lychee.
    """
    ident = re.sub(r"[\t\n\r ]+", " ", text)
    ident = re.sub(r"['\u2018\u2019\"\u201c\u201d]+", "", ident)
    ident = ident.strip().lower()
    ident = re.sub(r"[^a-z0-9-]", "-", ident)
    ident = re.sub(r"^([0-9-])", r"id-\1", ident)
    ident = re.sub(r"-[-]+", "-", ident)
    ident = re.sub(r"(?:^[-]+)|(?:[-]+$)", "", ident)
    return ident


@lru_cache(maxsize=None)
def myst_anchors(path: str) -> frozenset:
    """Every fragment MyST will generate for a source file.

    Headings, explicit `:label:`/`:name:` options, and `(target)=` blocks. An
    explicit `(target)=` on the line directly above a heading (the convention
    in style-guide/conventions.md:31) replaces that heading's own
    text-derived anchor rather than adding to it — MyST resolves the label,
    not the old implicit slug, once one is given.
    """
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8")
    except OSError:
        return frozenset()

    lines = text.splitlines()
    found = set()
    for i, line in enumerate(lines):
        stripped = line.strip()

        heading = re.match(r"^#{1,6}\s+(.*?)\s*#*$", stripped)
        if heading:
            prev = lines[i - 1].strip() if i > 0 else ""
            if re.match(r"^\([^)]+\)=\s*$", prev):
                continue
            title = heading.group(1)
            for pattern, repl in _INLINE_MD:
                title = pattern.sub(repl, title)
            found.add(myst_html_id(title))
            continue

        option = re.match(r"^:(?:label|name):\s+(\S+)\s*$", stripped)
        if option:
            found.add(myst_html_id(option.group(1)))
            continue

        target = re.match(r"^\(([^)]+)\)=\s*$", stripped)
        if target:
            found.add(myst_html_id(target.group(1)))

    found.discard("")
    return frozenset(found)


def _fragment_verdict(url: str) -> tuple[str, str]:
    """Judge a fragment lychee could not resolve, using MyST's slug rule."""
    split = urlsplit(url)
    fragment = unquote(split.fragment or "")
    target = unquote(split.path or "")

    if not fragment or not target:
        return HARD_FAIL, "fragment not found"

    if myst_html_id(fragment) in myst_anchors(target):
        return IGNORE, "MyST resolves this fragment"

    return HARD_FAIL, f"no heading or label '#{fragment}' in target"


def classify(entry: dict) -> tuple[str, str]:
    """Classify one lychee error entry as (verdict, reason).

    Entries whose status carries no code and no recognizable detail — lychee's
    "Error (cached)" repeats — return a verdict of None so the caller can make
    them inherit the verdict already established for that URL.
    """
    status = entry.get("status", {})
    code = status.get("code")

    if code is not None:
        if code in DEAD_CODES:
            return HARD_FAIL, f"HTTP {code} — resource is gone"
        return TOLERATED, f"HTTP {code}"

    url = entry.get("url", "")
    split = urlsplit(url)

    text = (status.get("text") or "") + " " + (status.get("details") or "")
    if "cannot find fragment" in text.lower():
        return _fragment_verdict(url)

    if split.scheme == "file":
        # A relative or root-relative link that resolves to nothing on disk.
        # This is the failure that 404s the deployed site.
        return HARD_FAIL, "local file not found"

    host = split.hostname or ""
    if not host:
        return HARD_FAIL, "no host in URL"

    if not host_resolves(host):
        return HARD_FAIL, f"{host} does not resolve"

    detail = status.get("details") or status.get("text") or "network error"
    return TOLERATED, detail


def _is_detail_less(entry: dict) -> bool:
    """True for lychee's stripped 'Error (cached)' repeats.

    When the same URL appears in several files, lychee reports the repeats from
    its in-run cache with the status detail removed. Those entries carry no
    information of their own and must inherit the verdict established for the
    URL elsewhere in the report.
    """
    status = entry.get("status", {})
    if status.get("code") is not None:
        return False
    text = (status.get("text") or "").strip()
    return "cached" in text.lower() and not status.get("details")


def collect_findings(report: dict) -> list[dict]:
    """Flatten a lychee report into classified findings.

    Reads error_map and timeout_map. Timeouts live in their own bucket and are
    absent from error_map, so a wrapper that reads only error_map drops them
    silently — which is what happened before this rewrite.
    """
    raw = []
    for filepath, entries in report.get("error_map", {}).items():
        for entry in entries:
            raw.append((filepath, entry, None))
    for filepath, entries in report.get("timeout_map", {}).items():
        for entry in entries:
            raw.append((filepath, entry, "request timed out"))

    # First pass: classify everything that carries its own information.
    verdict_by_url: dict[str, str] = {}
    classified = []
    for filepath, entry, forced_reason in raw:
        url = entry.get("url", "")
        if forced_reason is not None:
            verdict, reason = TOLERATED, forced_reason
        elif _is_detail_less(entry):
            verdict, reason = None, "cached repeat"
        else:
            verdict, reason = classify(entry)

        if verdict == HARD_FAIL:
            # A hard verdict for a URL applies to every occurrence of that URL,
            # including detail-less repeats in other files.
            verdict_by_url[url] = HARD_FAIL
        elif verdict == TOLERATED:
            verdict_by_url.setdefault(url, TOLERATED)
        elif verdict == IGNORE:
            verdict_by_url.setdefault(url, IGNORE)

        classified.append((filepath, entry, verdict, reason))

    # Second pass: resolve inheritance, then apply URL-level hard verdicts.
    findings = []
    for filepath, entry, verdict, reason in classified:
        url = entry.get("url", "")
        known = verdict_by_url.get(url)
        if verdict is None:
            # Unknown on its own; inherit. Default to tolerated rather than
            # inventing a failure from an entry that carries no evidence.
            verdict = known or TOLERATED
            reason = f"{reason} (inherited: {verdict})"
        elif known == HARD_FAIL:
            verdict = HARD_FAIL
        if verdict == IGNORE:
            continue
        findings.append(
            {
                "file": filepath,
                "url": url,
                "line": entry.get("span", {}).get("line", "?"),
                "verdict": verdict,
                "reason": reason,
            }
        )
    return findings


def changed_files(ref: str) -> set[str]:
    """Files modified relative to ref. Empty set if git cannot answer."""
    result = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=d", f"{ref}...HEAD"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(
            f"⚠️  could not diff against {ref} "
            f"({result.stderr.strip()}) — treating every failure as blocking",
            file=sys.stderr,
        )
        return None
    return {line.strip() for line in result.stdout.splitlines() if line.strip()}


@lru_cache(maxsize=1)
def _repo_root() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def _relative(path: str) -> str:
    """lychee reports absolute paths for some inputs; git reports repo-relative."""
    root = _repo_root()
    if root and path.startswith(root + "/"):
        return path[len(root) + 1 :]
    return path


def _print_group(heading: str, findings: list[dict]) -> None:
    print(f"\n{heading}\n")
    by_file = defaultdict(list)
    for f in findings:
        by_file[f["file"]].append(f)
    for filepath, entries in sorted(by_file.items()):
        print(f"  {_relative(filepath)}")
        for f in sorted(entries, key=lambda e: str(e["line"])):
            print(f"    [{f['line']}] {f['url']} — {f['reason']}")


def _print_tolerated(findings: list[dict]) -> None:
    """Summarize tolerated noise by host and reason rather than listing all of it."""
    if not findings:
        return
    grouped = Counter(
        (urlsplit(f["url"]).hostname or "?", f["reason"].split(" (inherited")[0])
        for f in findings
    )
    total = len(findings)
    print(f"\nℹ️  {total} tolerated failure(s) — blocked crawler or server hiccup,")
    print("   not evidence of a broken link:\n")
    for (host, reason), count in sorted(grouped.items(), key=lambda kv: -kv[1]):
        print(f"    {count:4d}  {host}  —  {reason}")


def _is_web(url: str) -> bool:
    return urlsplit(url).scheme in ("http", "https")


def default_paths(tracked: list[str] | None = None) -> list[str]:
    """Every tracked .md file outside UNCHECKED_PREFIXES, as repo-relative paths."""
    if tracked is None:
        result = subprocess.run(
            ["git", "ls-files", "*.md"], capture_output=True, text=True
        )
        if result.returncode != 0:
            raise CannotRun(f"git ls-files failed: {result.stderr.strip()}")
        tracked = result.stdout.splitlines()
    return sorted(
        t for t in tracked if t.endswith(".md") and not t.startswith(UNCHECKED_PREFIXES)
    )


# --- MyST {button} download targets --------------------------------------------
#
# See the "Download buttons" note in the module docstring for the rule.

BUTTON_RE = re.compile(r"\{button\}`[^`]*?<([^>`]+)>`")
GENERATOR_RECIPE = "scripts/build-protocols.py"
_FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*(.*)$")


def _markdown_files(paths: list[str]) -> list[pathlib.Path]:
    files = []
    for raw in paths:
        p = pathlib.Path(raw)
        if p.is_dir():
            files.extend(sorted(p.rglob("*.md")))
        elif p.suffix == ".md" and p.exists():
            files.append(p)
    return files


def extract_button_targets(text: str) -> list[tuple[int, str]]:
    """Return (line, target) for each {button} role outside a plain code fence.

    A fence whose info string does not start with "{" is a code sample, such as
    documentation about the role syntax, so its contents are not links.
    """
    found = []
    code_fence = None
    for number, line in enumerate(text.splitlines(), start=1):
        fence = _FENCE_RE.match(line)
        if code_fence is not None:
            if fence and fence.group(1)[0] == code_fence[0] and (
                len(fence.group(1)) >= len(code_fence) and not fence.group(2)
            ):
                code_fence = None
            continue
        if fence and not fence.group(2).startswith("{"):
            code_fence = fence.group(1)
            continue
        for match in BUTTON_RE.finditer(line):
            found.append((number, match.group(1).strip()))
    return found


def judge_button_target(
    page: pathlib.Path, target: str, tracked: set[str], root: pathlib.Path
) -> tuple[str, str] | None:
    """Judge a local button target. None means a reader can obtain it."""
    local = unquote(urlsplit(target).path)
    base = root if local.startswith("/") else page.parent
    resolved = base / local.lstrip("/")
    if resolved.exists():
        return None

    gen_dir = next((a for a in [resolved, *resolved.parents] if a.name == "generated"), None)
    if gen_dir is not None:
        if gen_dir.is_dir() and any(gen_dir.iterdir()):
            return HARD_FAIL, "generated file not found (generators ran, this name was not produced)"
        page_rel = page.resolve().relative_to(root.resolve()).as_posix()
        if page_rel in tracked and GENERATOR_RECIPE in tracked:
            return None
        return HARD_FAIL, f"generated file with no tracked recipe ({GENERATOR_RECIPE} or the page is untracked)"

    return HARD_FAIL, "local file not found"


def _tracked_files(root: pathlib.Path) -> set[str]:
    result = subprocess.run(
        ["git", "ls-files"], capture_output=True, text=True, cwd=root
    )
    if result.returncode != 0:
        raise CannotRun(f"git ls-files failed: {result.stderr.strip()}")
    return set(result.stdout.splitlines())


def button_findings(
    paths: list[str], offline_only: bool = False, root: pathlib.Path | None = None
) -> tuple[list[dict], list[dict], int]:
    """Check {button} targets. Returns (internal, external, target count)."""
    root = root or pathlib.Path(_repo_root() or ".")
    tracked = _tracked_files(root)
    internal, web, count = [], [], 0
    for page in _markdown_files(paths):
        for line, target in extract_button_targets(page.read_text(encoding="utf-8")):
            count += 1
            if _is_web(target):
                web.append((page, line, target))
                continue
            verdict = judge_button_target(page, target, tracked, root)
            if verdict:
                internal.append(
                    {"file": str(page), "url": target, "line": line,
                     "verdict": verdict[0], "reason": verdict[1]}
                )

    external = []
    if web and not offline_only:
        # Hand the web targets to lychee as ordinary links so the existing
        # classifier judges them, then point each finding back at its page.
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            probe = pathlib.Path(tmp) / "button-targets.md"
            probe.write_text("".join(f"<{t}>\n\n" for _, _, t in web), encoding="utf-8")
            findings = collect_findings(_run_lychee([str(probe)], offline=False))
        origin = {}
        for page, line, target in web:
            origin.setdefault(target, (page, line))
        for f in findings:
            page, line = origin.get(f["url"], (probe, "?"))
            external.append({**f, "file": str(page), "line": line})
    return internal, external, count


def run_pass(label: str, paths: list[str], offline: bool) -> list[dict]:
    report = _run_lychee(paths, offline=offline)
    findings = collect_findings(report)

    # The two passes overlap: the network pass also resolves internal links, so
    # without this a broken relative link would be reported by both. Pass A owns
    # internal links; Pass B owns web links only.
    if offline:
        findings = [f for f in findings if not _is_web(f["url"])]
    else:
        findings = [f for f in findings if _is_web(f["url"])]

    successful = report.get("successful", 0)
    total = report.get("total", 0)
    excludes = report.get("excludes", 0)
    hard = sum(1 for f in findings if f["verdict"] == HARD_FAIL)
    print(
        f"{label}: {successful}/{total} OK, {hard} broken, "
        f"{len(findings) - hard} tolerated, {excludes} excluded"
    )
    return findings


def main() -> int:
    argv = sys.argv[1:]

    offline_only = "--offline-only" in argv
    argv = [a for a in argv if a != "--offline-only"]

    blame_ref = None
    if "--blame-changed" in argv:
        i = argv.index("--blame-changed")
        if i + 1 >= len(argv):
            print("ERROR: --blame-changed requires a git ref", file=sys.stderr)
            return EXIT_CANNOT_RUN
        blame_ref = argv[i + 1]
        del argv[i : i + 2]

    try:
        paths = argv or default_paths()
        internal = run_pass("internal (offline)", paths, offline=True)
        external = [] if offline_only else run_pass("external", paths, offline=False)
        b_internal, b_external, b_count = button_findings(paths, offline_only)
        internal += b_internal
        external += b_external
        print(f"download buttons: {b_count} target(s), {len(b_internal) + len(b_external)} finding(s)")
    except CannotRun as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return EXIT_CANNOT_RUN

    # Internal links are ours to get right, so a failure blocks no matter which
    # files the branch touched.
    blocking = [f for f in internal if f["verdict"] == HARD_FAIL]
    tolerated = [f for f in internal + external if f["verdict"] == TOLERATED]
    external_broken = [f for f in external if f["verdict"] == HARD_FAIL]

    unblamed = []
    if blame_ref is None:
        blocking += external_broken
    else:
        touched = changed_files(blame_ref)
        if touched is None:
            blocking += external_broken
        else:
            for f in external_broken:
                if _relative(f["file"]) in touched:
                    blocking.append(f)
                else:
                    unblamed.append(f)

    _print_tolerated(tolerated)

    if unblamed:
        _print_group(
            f"⚠️  {len(unblamed)} pre-existing broken link(s) in files this branch "
            "did not modify — not blocking, but they need fixing:",
            unblamed,
        )

    if blocking:
        _print_group(f"❌ {len(blocking)} broken link(s):", blocking)
        return EXIT_FAILURES

    if unblamed:
        print("\n✅ nothing broken in the files this branch modified")
    else:
        print("\n✅ no broken links")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
