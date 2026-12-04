#!/usr/bin/env python3
"""Fail when a product repository does not enforce the two-name branch budget.

Branch names are tools/check-branch-names.py. This command reads repository
settings and ruleset details. It does not list, create, or delete refs, and it
does not audit the constitution repository's named ruleset.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

ALLOWED_REFS = {"refs/heads/main", "refs/heads/staging"}


def _repository_name(repository: str) -> str:
    if repository.count("/") != 1 or any(part in {"", ".", ".."} or "/" in part for part in repository.split("/")):
        raise ValueError("repository must be owner/name")
    return repository


def budget_errors(repository: object, rulesets: object) -> list[str]:
    """Return enforcement failures. A legal branch list is not an input."""
    errors: list[str] = []
    if not isinstance(repository, dict) or repository.get("delete_branch_on_merge") is not True:
        errors.append("automatic head-branch deletion must be enabled")
    if (not isinstance(rulesets, list) or len(rulesets) >= 100
            or any(not isinstance(item, dict) or type(item.get("id")) is not int for item in rulesets)
            or len({item["id"] for item in rulesets if isinstance(item, dict)} ) != len(rulesets if isinstance(rulesets, list) else [])):
        return errors + ["ruleset listing is invalid or incomplete"]
    if not any(_enforces_budget(item) for item in rulesets):
        errors.append("no active creation ruleset excludes exactly refs/heads/main and refs/heads/staging without bypass")
    return errors


def _enforces_budget(detail: dict[str, object]) -> bool:
    if detail.get("target") != "branch" or detail.get("enforcement") != "active":
        return False
    if detail.get("bypass_actors") != [] or detail.get("current_user_can_bypass") != "never":
        return False
    conditions = detail.get("conditions")
    refs = conditions.get("ref_name") if isinstance(conditions, dict) else None
    if not isinstance(refs, dict) or refs.get("include") != ["~ALL"]:
        return False
    excluded = refs.get("exclude")
    if (not isinstance(excluded, list) or len(excluded) != 2
            or any(not isinstance(name, str) for name in excluded)
            or set(excluded) != ALLOWED_REFS):
        return False
    return detail.get("rules") == [{"type": "creation"}]


def fetch_json(repository: str, path: str) -> object:
    result = subprocess.run(
        ["gh", "api", f"repos/{repository}{path}"],
        check=True, timeout=30, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if len(result.stdout) > 1_000_000:
        raise ValueError("GitHub response exceeds audit size limit")
    return json.loads(result.stdout)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a product repository's branch-budget enforcement.")
    parser.add_argument("--repo", required=True, help="owner/name")
    args = parser.parse_args()
    try:
        repository_name = _repository_name(args.repo)
        repository = fetch_json(repository_name, "")
        listing = fetch_json(repository_name, "/rulesets?per_page=100")
        if not isinstance(listing, list) or len(listing) >= 100:
            raise ValueError("ruleset listing is invalid or incomplete")
        details: list[object] = []
        for item in listing:
            if not isinstance(item, dict) or type(item.get("id")) is not int:
                raise ValueError("ruleset listing is invalid or incomplete")
            detail = fetch_json(repository_name, f"/rulesets/{item['id']}")
            if (not isinstance(detail, dict) or detail.get("id") != item["id"]
                    or not isinstance(detail.get("bypass_actors"), list)):
                raise ValueError("ruleset detail is mismatched or redacted; authenticate gh")
            details.append(detail)
        errors = budget_errors(repository, details)
    except (OSError, subprocess.SubprocessError, ValueError, json.JSONDecodeError) as exc:
        print(f"UNVERIFIED: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("FAIL: " + "; ".join(errors), file=sys.stderr)
        return 1
    print(f"PASS: {args.repo} enforces the two-name branch budget")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
