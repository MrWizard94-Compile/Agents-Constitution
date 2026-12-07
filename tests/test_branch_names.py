from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("branch_names", ROOT / "tools/check-branch-names.py")
assert SPEC and SPEC.loader
NAMES = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(NAMES)


class BranchNameTests(unittest.TestCase):
    def test_main_and_staging_pass(self):
        self.assertEqual(NAMES.unexpected_branches(["main"]), [])
        self.assertEqual(NAMES.unexpected_branches(["staging", "main"]), [])

    def test_extra_name_fails_without_calling_the_network(self):
        errors = NAMES.unexpected_branches(["main", "feature/example", "staging"])
        self.assertEqual(errors, ["unexpected branch names: feature/example"])

    def test_incomplete_listing_fails(self):
        self.assertTrue(NAMES.unexpected_branches(["staging"]))
        self.assertTrue(NAMES.unexpected_branches(["main", "main"]))
        self.assertTrue(NAMES.unexpected_branches("main"))

    def test_closeout_allows_only_main(self):
        self.assertEqual(NAMES.unexpected_branches(["main"], closeout=True), [])
        errors = NAMES.unexpected_branches(["main", "staging"], closeout=True)
        self.assertEqual(errors, ["closeout requires main only; unretired branch names: staging"])
        extra = NAMES.unexpected_branches(["main", "staging", "feature/x"], closeout=True)
        self.assertEqual(
            extra,
            ["closeout requires main only; unretired branch names: feature/x, staging"],
        )
        missing_main = NAMES.unexpected_branches(["staging"], closeout=True)
        self.assertEqual(
            missing_main,
            [
                "default listing must include main",
                "closeout requires main only; unretired branch names: staging",
            ],
        )
