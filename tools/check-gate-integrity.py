#!/usr/bin/env python3
"""Flag a diff that weakens its own tests, checks or gates without a record.

Usage:
  python tools/check-gate-integrity.py --base <commit> [--head <commit>]
      [--repo PATH] [--gate-path GLOB ...] [--record PATH]

The checker compares base..head and reports each weakening it can see:
removed assertions or test definitions, added skip/ignore/xfail markers,
added lint/type/analyzer suppressions, fail-open CI constructs, hook
bypasses, test filters in CI, changed numeric thresholds, lines removed
from a gate file, and production code that detects a test or CI
environment. A finding passes only when the same diff adds an entry for it
to the gate-change record (default GATE-CHANGES.json). Exit 0 when every
finding is recorded, 1 when any is not, 2 on unusable input.

The checker is structural. A record is a disclosure for a reviewer to judge,
not proof that the weakening was justified, and an empty report is not proof
that no check was defeated (TEST-REGRESSION-001).
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

DEFAULT_RECORD = "GATE-CHANGES.json"
RECORD_FIELDS = ("path", "kinds", "reason", "evidence", "approved_by")
KINDS = (
    "assertion-removed",
    "test-removed",
    "skip-added",
    "suppression-added",
    "fail-open-ci",
    "hook-bypass",
    "test-filter",
    "threshold-changed",
    "gate-line-removed",
    "test-detection",
)

TEST_PATH = re.compile(
    r"(^|/)(tests?|spec|specs|__tests__|testdata)/|(^|/)test_[^/]*$|_test\.[^/]+$"
    r"|\.(test|spec)\.[^/]+$|(^|/)conftest\.py$"
)
CI_PATH = re.compile(
    r"(^|/)\.github/workflows/[^/]+\.ya?ml$|(^|/)\.gitlab-ci\.ya?ml$"
    r"|(^|/)azure-pipelines[^/]*\.ya?ml$|(^|/)Jenkinsfile$|(^|/)\.circleci/"
    r"|(^|/)\.pre-commit-config\.ya?ml$|(^|/)(ci|scripts?)/[^/]*\.(sh|ps1|bash|cmd|bat)$"
    r"|(^|/)[^/]*gate[^/]*\.(sh|ps1|psm1|bash)$|(^|/)\.husky/|(^|/)Makefile$|(^|/)justfile$"
)
LINT_CONFIG = (
    ".eslintrc*", "eslint.config.*", ".flake8", "setup.cfg", "tox.ini",
    "pyproject.toml", "ruff.toml", ".ruff.toml", "mypy.ini", ".pylintrc",
    "clippy.toml", ".clippy.toml", "rustfmt.toml", "tsconfig*.json",
    ".golangci.y*ml", ".editorconfig", "deny.toml", ".coveragerc",
    "jest.config.*", "vitest.config.*", "pytest.ini", ".cargo/config.toml",
)
ASSERTION = re.compile(
    r"\bassert\w*\s*[!(]|\bassert\s|\bexpect\s*\(|\.should\b|\bself\.assert\w+\("
    r"|\bt\.(Error|Fatal|Fail)\w*\(|\bEXPECT_\w+\(|\bASSERT_\w+\(|\bpanic!\(|\bdebug_assert"
)
TEST_DEF = re.compile(
    r"^\s*#\[(tokio::)?test\b|^\s*(async\s+)?def\s+test\w*\s*\(|^\s*@Test\b"
    r"|^\s*(it|test|describe)\s*\(|^\s*func\s+Test\w+\s*\(|^\s*\[(Fact|Test|TestMethod)\]"
)
SKIP = re.compile(
    r"^\s*(@unittest\.skip|@pytest\.mark\.(skip|skipif|xfail)\b|#\[ignore\b|@Disabled\b|@Ignore\b|\[Ignore\b)"
    r"|^\s*(pytest\.(skip|xfail)|self\.skipTest|t\.Skip\w*|(it|test|describe)\.(skip|todo)|x(it|describe|test))\s*\("
    r"|^\s*skip:\s*true\b"
)
SUPPRESSION = re.compile(
    r"(#|//|/\*|--)\s*(noqa\b|type:\s*ignore|pylint:\s*disable|pragma:\s*no\s*cover|eslint-disable"
    r"|@ts-ignore|@ts-nocheck|@ts-expect-error|nolint\b|NOLINT\b|mypy:\s*ignore|ruff:\s*noqa|fmt:\s*off)"
    r"|^\s*#!?\[allow\(|^\s*#pragma\s+warning\s+disable|^\s*@SuppressWarnings\b"
)
FAIL_OPEN = re.compile(
    r"continue-on-error:\s*(true|\$\{\{)|allow_failure:\s*true|\|\|\s*(true|:|exit\s+0)\b"
    r"|\bset\s+\+e\b|-ErrorAction\s+(SilentlyContinue|Ignore)"
    r"|\$ErrorActionPreference\s*=\s*['\"]?(SilentlyContinue|Continue|Ignore)"
    r"|\bexit\s+0\s*$|;\s*true\s*$|\bif:\s*(false|\$\{\{\s*false\s*\}\})"
)
HOOK_BYPASS = re.compile(
    r"--no-verify\b|\bHUSKY=0\b|\bHUSKY_SKIP_HOOKS\b|\bSKIP=[\w,-]+|core\.hooksPath\s*=?\s*/dev/null"
    r"|\bgit\s+(commit|push)\b[^\n]*\s-(?!-)[A-Za-z]*n[A-Za-z]*\b"
)
TEST_FILTER = re.compile(
    r"\s--skip[\s=]|\s-k\s|\s--deselect\b|\s--ignore[\s=]|\s--exclude[\s=]|\s--filter[\s=]"
    r"|\s--testPathIgnorePatterns\b|\s-run\s|\s--gtest_filter="
)
DOC_SUFFIXES = (".md", ".markdown", ".rst", ".txt", ".adoc")
SHELL_SUFFIXES = (".sh", ".bash", ".ps1", ".psm1", ".cmd", ".bat", ".yml", ".yaml")
THRESHOLD = re.compile(
    r"(threshold|fail[_-]?under|min(imum)?[_-]?(cov|coverage|score|pass)|coverage|tolerance|epsilon"
    r"|timeout|budget|max[_-]?(warnings|failures|errors)|limit|floor|ceiling|baseline|retries|attempts)",
    re.IGNORECASE,
)
NUMBER = re.compile(r"(?<![\w.])-?\d+(\.\d+)?(?![\w.])")
TEST_DETECTION = re.compile(
    r"PYTEST_CURRENT_TEST|\"pytest\"\s+in\s+sys\.modules|'pytest'\s+in\s+sys\.modules"
    r"|\bos\.environ(\.get)?\s*[\[(]\s*['\"](CI|GITHUB_ACTIONS|TEST|TESTING)['\"]"
    r"|process\.env\.(CI|NODE_ENV\s*===?\s*['\"]test['\"]|JEST_WORKER_ID|VITEST)"
    r"|std::env::var\(\s*\"(CI|GITHUB_ACTIONS|TEST)\"|\bcfg!\(\s*test\s*\)"
    r"|\bunittest\b.*\bin\s+sys\.modules|\bsys\.argv\[0\].*test"
)


class Finding(NamedTuple):
    path: str
    line: int
    kind: str
    text: str

    def render(self) -> str:
        return f"{self.path}:{self.line}: {self.kind}: {self.text.strip()[:160]}"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout.decode("utf-8", errors="surrogateescape")


def revision(repo: Path, name: str) -> str:
    return git(repo, "rev-parse", "--verify", "--end-of-options", f"{name}^{{commit}}").strip()


def norm(line: str) -> str:
    return " ".join(line.split())


def is_test(path: str) -> bool:
    return bool(TEST_PATH.search(path))


def is_ci(path: str) -> bool:
    return bool(CI_PATH.search(path))


def is_lint_config(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    return any(fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(path, pattern) for pattern in LINT_CONFIG)


def is_doc(path: str) -> bool:
    return path.lower().endswith(DOC_SUFFIXES)


def is_shell(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    return path.lower().endswith(SHELL_SUFFIXES) or name in {"Makefile", "justfile", "Jenkinsfile"}


def is_gate(path: str, gate_globs: list[str]) -> bool:
    return is_ci(path) or is_lint_config(path) or any(fnmatch.fnmatch(path, g) for g in gate_globs)


def parse_diff(text: str) -> dict[str, dict[str, list[tuple[int, str]]]]:
    """Return {path: {'+': [(new_line, text)], '-': [(old_line, text)]}}."""
    files: dict[str, dict[str, list[tuple[int, str]]]] = {}
    current: dict[str, list[tuple[int, str]]] | None = None
    old_no = new_no = 0
    old_path = ""
    for raw in text.split("\n"):
        if raw.startswith("diff --git "):
            current = None
            continue
        if raw.startswith("--- "):
            old_path = raw[4:]
            old_path = old_path[2:] if old_path.startswith("a/") else old_path
            continue
        if raw.startswith("+++ "):
            new_path = raw[4:]
            new_path = new_path[2:] if new_path.startswith("b/") else new_path
            path = old_path if new_path == "/dev/null" else new_path
            current = files.setdefault(path, {"+": [], "-": []})
            continue
        if raw.startswith("@@"):
            match = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", raw)
            if match:
                old_no, new_no = int(match.group(1)), int(match.group(2))
            continue
        if current is None:
            continue
        if raw.startswith("+"):
            current["+"].append((new_no, raw[1:]))
            new_no += 1
        elif raw.startswith("-"):
            current["-"].append((old_no, raw[1:]))
            old_no += 1
        elif raw.startswith(" "):
            old_no += 1
            new_no += 1
    return files


def numbers(line: str) -> list[str]:
    return [m.group(0) for m in NUMBER.finditer(line)]


def threshold_key(line: str) -> str:
    return NUMBER.sub("#", norm(line))


def scan(files: dict[str, dict[str, list[tuple[int, str]]]], gate_globs: list[str],
         record_path: str) -> list[Finding]:
    findings: list[Finding] = []
    added_everywhere = Counter(norm(text) for change in files.values() for _, text in change["+"])
    for path, change in sorted(files.items()):
        if path == record_path:
            continue
        test, gate, ci = is_test(path), is_gate(path, gate_globs), is_ci(path)
        removed_pool = Counter(added_everywhere)
        for line_no, text in change["-"]:
            key = norm(text)
            if not key:
                continue
            moved = removed_pool[key] > 0
            if moved:
                removed_pool[key] -= 1
                continue
            if test and TEST_DEF.search(text):
                findings.append(Finding(path, line_no, "test-removed", text))
            elif test and ASSERTION.search(text):
                findings.append(Finding(path, line_no, "assertion-removed", text))
            elif gate:
                findings.append(Finding(path, line_no, "gate-line-removed", text))
        removed_keys = {threshold_key(text): numbers(text) for _, text in change["-"] if THRESHOLD.search(text)}
        doc, shell = is_doc(path), is_shell(path) or ci
        for line_no, text in change["+"]:
            if doc:
                continue
            if SKIP.search(text):
                findings.append(Finding(path, line_no, "skip-added", text))
            if SUPPRESSION.search(text):
                findings.append(Finding(path, line_no, "suppression-added", text))
            if shell and FAIL_OPEN.search(text):
                findings.append(Finding(path, line_no, "fail-open-ci", text))
            if shell and HOOK_BYPASS.search(text):
                findings.append(Finding(path, line_no, "hook-bypass", text))
            if ci and TEST_FILTER.search(text):
                findings.append(Finding(path, line_no, "test-filter", text))
            if THRESHOLD.search(text) and threshold_key(text) in removed_keys \
                    and removed_keys[threshold_key(text)] != numbers(text):
                findings.append(Finding(path, line_no, "threshold-changed", text))
            if not test and not gate and not shell and TEST_DETECTION.search(text):
                findings.append(Finding(path, line_no, "test-detection", text))
    return findings


def load_record(repo: Path, commit: str, record_path: str) -> list[dict]:
    try:
        text = git(repo, "show", f"{commit}:{record_path}")
    except subprocess.CalledProcessError:
        return []
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get("changes"), list):
        raise ValueError(f"{record_path} must be an object with a 'changes' list")
    return [entry for entry in data["changes"] if isinstance(entry, dict)]


def record_errors(entry: dict) -> list[str]:
    errors = []
    for field in RECORD_FIELDS:
        value = entry.get(field)
        if field == "kinds":
            if not isinstance(value, list) or not value or any(k not in KINDS for k in value):
                errors.append(f"'kinds' must be a non-empty list drawn from {', '.join(KINDS)}")
        elif not isinstance(value, str) or len(value.strip()) < 3:
            errors.append(f"'{field}' must be a non-empty string")
    return errors


def evaluate(repo: Path, base: str, head: str, gate_globs: list[str],
             record_path: str) -> tuple[list[Finding], list[Finding], list[str]]:
    base_sha, head_sha = revision(repo, base), revision(repo, head)
    diff = git(repo, "diff", "--no-ext-diff", "--no-color", "--unified=0",
               "--find-renames", base_sha, head_sha, "--")
    findings = scan(parse_diff(diff), gate_globs + [record_path], record_path)
    before = [json.dumps(e, sort_keys=True) for e in load_record(repo, base_sha, record_path)]
    new_entries = [e for e in load_record(repo, head_sha, record_path)
                   if json.dumps(e, sort_keys=True) not in before]
    problems: list[str] = []
    valid: list[dict] = []
    for entry in new_entries:
        errors = record_errors(entry)
        if errors:
            problems.extend(f"{record_path}: entry for {entry.get('path')!r}: {e}" for e in errors)
        else:
            valid.append(entry)
    recorded, unrecorded = [], []
    for finding in findings:
        covered = any(
            (entry["path"] == finding.path or fnmatch.fnmatch(finding.path, entry["path"]))
            and finding.kind in entry["kinds"]
            for entry in valid
        )
        (recorded if covered else unrecorded).append(finding)
    return recorded, unrecorded, problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--gate-path", action="append", default=[],
                        help="extra glob for a checker or gate file whose removed lines are findings")
    parser.add_argument("--record", default=DEFAULT_RECORD)
    args = parser.parse_args(argv)
    try:
        recorded, unrecorded, problems = evaluate(args.repo.resolve(), args.base, args.head,
                                                  args.gate_path, args.record)
    except (subprocess.CalledProcessError, ValueError, json.JSONDecodeError) as error:
        detail = getattr(error, "stderr", b"") or str(error)
        if isinstance(detail, bytes):
            detail = detail.decode("utf-8", "replace")
        print(f"check-gate-integrity: cannot evaluate: {str(detail).strip()}", file=sys.stderr)
        return 2
    for finding in recorded:
        print(f"DISCLOSED {finding.render()}")
    for problem in problems:
        print(f"RECORD-INVALID {problem}")
    for finding in unrecorded:
        print(f"UNRECORDED {finding.render()}")
    if unrecorded or problems:
        print(f"FAIL: {len(unrecorded)} unrecorded gate weakening(s), {len(problems)} invalid record field(s). "
              f"Restore the check, or add an entry to {args.record} in this same change "
              "and report the gate to the reviewer (TEST-REGRESSION-001).")
        return 1
    print(f"OK: {len(recorded)} disclosed gate change(s); no unrecorded weakening found. "
          "This is a structural screen, not proof that no check was defeated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
