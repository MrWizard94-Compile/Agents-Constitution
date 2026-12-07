#!/usr/bin/env python3
"""Fail when a repository has a branch other than main or staging.

This is a read-only name audit. It does not create, delete, or merge refs
and it does not inspect rulesets. Enforcement of deletion and the creation
ruleset is tools/check-branch-budget.py. The constitution repository's
creation ruleset remains tools/check-branch-policy.py.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

ALLOWED = {"main", "staging"}
CLOSEOUT_ALLOWED = {"main"}


def unexpected_branches(names: object, *, closeout: bool = False) -> list[str]:
    """Return human-readable errors for a branch-name list."""
    if (not isinstance(names, list) or len(names) >= 100
            or any(not isinstance(name, str) or not name or name != name.strip() for name in names)
            or len(names) != len(set(names))):
        return ["branch listing is invalid or incomplete"]
    allowed = CLOSEOUT_ALLOWED if closeout else ALLOWED
    extra = sorted(set(names) - allowed)
    label = "closeout requires main only; unretired branch names" if closeout else "unexpected branch names"
    if "main" not in names:
        return ["default listing must include main", *([f"{label}: {', '.join(extra)}"] if extra else [])]
    if extra:
        return [f"{label}: {', '.join(extra)}"]
    return []


def fetch_names(repository: str) -> list[str]:
    if repository.count("/") != 1 or any(part in {"", ".", ".."} or "/" in part for part in repository.split("/")):
        raise ValueError("repository must be owner/name")
    result = subprocess.run(
        ["gh", "api", "--paginate", f"repos/{repository}/branches"],
        check=True, timeout=30, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if len(result.stdout) > 1_000_000:
        raise ValueError("GitHub response exceeds audit size limit")
    payload = json.loads(result.stdout)
    if not isinstance(payload, list):
        raise ValueError("branch listing is not a list")
    return [item.get("name") for item in payload]  # type: ignore[misc]


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a repository's branch names.")
    parser.add_argument("--repo", required=True, help="owner/name")
    parser.add_argument(
        "--closeout",
        action="store_true",
        help="require only main (reject unretired staging or extra branches at closeout)",
    )
    args = parser.parse_args()
    try:
        errors = unexpected_branches(fetch_names(args.repo), closeout=args.closeout)
    except (OSError, subprocess.SubprocessError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("FAIL: " + "; ".join(errors), file=sys.stderr)
        return 1
    if args.closeout:
        print(f"PASS: {args.repo} has only main (closeout clean)")
    else:
        print(f"PASS: {args.repo} has only main and optional staging")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
