from __future__ import annotations

import importlib.util
import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("branch_budget", ROOT / "tools/check-branch-budget.py")
assert SPEC and SPEC.loader
BUDGET = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUDGET)


def ruleset(**changes: object) -> dict[str, object]:
    detail: dict[str, object] = {
        "id": 28766602,
        "name": "example two-branch budget",
        "target": "branch",
        "enforcement": "active",
        "bypass_actors": [],
        "current_user_can_bypass": "never",
        "conditions": {"ref_name": {
            "include": ["~ALL"],
            "exclude": ["refs/heads/staging", "refs/heads/main"],
        }},
        "rules": [{"type": "creation"}],
    }
    detail.update(changes)
    return detail


class BranchBudgetTests(unittest.TestCase):
    def test_enabled_deletion_and_exact_creation_ruleset_pass(self):
        repository = {"delete_branch_on_merge": True, "default_branch": "main"}
        self.assertEqual(BUDGET.budget_errors(repository, [ruleset()]), [])
        self.assertEqual(BUDGET.budget_errors(repository, [ruleset(), {"id": 9, "name": "other"}]), [])

    def test_disabled_deletion_or_missing_ruleset_fails_without_network(self):
        good = ruleset()
        self.assertIn("automatic head-branch deletion must be enabled",
                      BUDGET.budget_errors({"delete_branch_on_merge": False}, [good]))
        self.assertIn("automatic head-branch deletion must be enabled",
                      BUDGET.budget_errors({"delete_branch_on_merge": 1}, [good]))
        self.assertTrue(BUDGET.budget_errors({"delete_branch_on_merge": True}, []))
        self.assertTrue(any("without bypass" in error for error in BUDGET.budget_errors({"delete_branch_on_merge": True}, [])))

    def test_wrong_shape_bypass_or_extra_rule_fails(self):
        repository = {"delete_branch_on_merge": True}
        mutations = [
            {"enforcement": "evaluate"},
            {"target": "tag"},
            {"bypass_actors": [{"actor_id": 1}]},
            {"current_user_can_bypass": "always"},
            {"rules": [{"type": "creation"}, {"type": "update"}]},
            {"rules": []},
        ]
        for changes in mutations:
            with self.subTest(changes=changes):
                self.assertTrue(BUDGET.budget_errors(repository, [ruleset(**changes)]))
        broken = ruleset()
        broken["conditions"] = {"ref_name": {"include": ["refs/heads/feature/*"], "exclude": ["refs/heads/main", "refs/heads/staging"]}}
        self.assertTrue(BUDGET.budget_errors(repository, [broken]))
        wildcard = ruleset()
        wildcard["conditions"] = {"ref_name": {"include": ["~ALL"], "exclude": ["refs/heads/main", "refs/heads/*"]}}
        self.assertTrue(BUDGET.budget_errors(repository, [wildcard]))
        only_main = ruleset()
        only_main["conditions"] = {"ref_name": {"include": ["~ALL"], "exclude": ["refs/heads/main", "refs/heads/main"]}}
        self.assertTrue(BUDGET.budget_errors(repository, [only_main]))

    def test_incomplete_listing_fails(self):
        repository = {"delete_branch_on_merge": True}
        self.assertTrue(BUDGET.budget_errors(repository, None))
        self.assertTrue(BUDGET.budget_errors(repository, [ruleset(), ruleset()]))
        self.assertTrue(BUDGET.budget_errors(repository, [{"id": True}]))
        self.assertTrue(BUDGET.budget_errors(repository, [ruleset(id=index) for index in range(100)]))

    def test_cli_distinguishes_pass_fail_and_unverified(self):
        good = ruleset()
        listing = [{"id": good["id"], "name": good["name"]}]
        cases = (
            ([ {"delete_branch_on_merge": True}, listing, good ], 0, "PASS:"),
            ([ {"delete_branch_on_merge": False}, listing, good ], 1, "FAIL:"),
            (subprocess.CalledProcessError(1, ["gh", "api"]), 2, "UNVERIFIED:"),
            ([{"delete_branch_on_merge": True}, listing, {"id": good["id"]}], 2, "UNVERIFIED:"),
        )
        for responses, expected, prefix in cases:
            with self.subTest(code=expected):
                stdout, stderr = io.StringIO(), io.StringIO()
                with patch.object(sys, "argv", ["check-branch-budget.py", "--repo", "owner/name"]), patch.object(BUDGET, "fetch_json", side_effect=responses), redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(BUDGET.main(), expected)
                self.assertTrue((stdout.getvalue() + stderr.getvalue()).startswith(prefix) or prefix in stdout.getvalue() + stderr.getvalue(), stdout.getvalue() + stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
