from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / "tools" / "check-gate-integrity.py"
spec = importlib.util.spec_from_file_location("wpai_gate_integrity", SOURCE)
assert spec and spec.loader
GATE = importlib.util.module_from_spec(spec)
spec.loader.exec_module(GATE)

BASE_TEST = """import unittest
from codec import pack, unpack


class CodecTests(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(unpack(pack(5)), 5)

    def test_layout(self):
        self.assertEqual(pack(1), 0b10)
"""
BASE_WORKFLOW = """name: ci
on: [pull_request]
jobs:
  test:
    runs-on: ubuntu-24.04
    steps:
      - run: python -m unittest discover -s tests
      - run: python tools/lint.py
"""
BASE_CONFIG = "[coverage]\nfail_under = 90\n"


class GateIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.git("init", "-q")
        self.write("tests/test_codec.py", BASE_TEST)
        self.write(".github/workflows/ci.yml", BASE_WORKFLOW)
        self.write("codec.py", "def pack(v):\n    return v << 1\n\n\ndef unpack(v):\n    return v >> 1\n")
        self.write("tools/lint.py", "import sys\nCHECKS = ['no-todo', 'no-print']\nsys.exit(run(CHECKS))\n")
        self.write(".coveragerc", BASE_CONFIG)
        self.base = self.commit()

    def git(self, *args: str) -> str:
        done = subprocess.run(
            ["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid",
             "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args],
            cwd=self.root, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8",
        )
        return done.stdout.strip()

    def write(self, path: str, content: str):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="")

    def commit(self) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "fixture")
        return self.git("rev-parse", "HEAD")

    def run_gate(self, *extra: str) -> tuple[int, str]:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = GATE.main(["--repo", str(self.root), "--base", self.base, *extra])
        return code, output.getvalue()

    def edit(self, path: str, old: str, new: str):
        text = (self.root / path).read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.write(path, text.replace(old, new, 1))

    def assert_flags(self, kind: str, *extra: str):
        self.commit()
        code, output = self.run_gate(*extra)
        self.assertEqual(code, 1, output)
        self.assertIn(f"UNRECORDED", output)
        self.assertIn(f": {kind}: ", output)
        return output

    def record(self, path: str, kinds: list[str], **override: str):
        entry = {"path": path, "kinds": kinds,
                 "reason": "approved contract change: layout bit moved",
                 "evidence": "independent decoder fixture still fails on a wrong shift",
                 "approved_by": "Human Director, review thread 1"}
        entry.update(override)
        self.write("GATE-CHANGES.json", json.dumps({"changes": [entry]}, indent=2) + "\n")

    def test_clean_additions_pass(self):
        self.edit("tests/test_codec.py", "        self.assertEqual(pack(1), 0b10)\n",
                  "        self.assertEqual(pack(1), 0b10)\n        self.assertEqual(pack(3), 0b110)\n")
        self.commit()
        code, output = self.run_gate()
        self.assertEqual(code, 0, output)

    def test_moved_assertion_is_not_a_removal(self):
        self.edit("tests/test_codec.py", "    def test_round_trip(self):\n        self.assertEqual(unpack(pack(5)), 5)\n\n", "")
        self.edit("tests/test_codec.py", "        self.assertEqual(pack(1), 0b10)\n",
                  "        self.assertEqual(pack(1), 0b10)\n\n    def test_round_trip(self):\n        self.assertEqual(unpack(pack(5)), 5)\n")
        self.commit()
        code, output = self.run_gate()
        self.assertEqual(code, 0, output)

    def test_removed_assertion_is_flagged(self):
        self.edit("tests/test_codec.py", "        self.assertEqual(pack(1), 0b10)\n", "        pack(1)\n")
        self.assert_flags("assertion-removed")

    def test_deleted_test_file_is_flagged(self):
        (self.root / "tests/test_codec.py").unlink()
        self.assert_flags("test-removed")

    def test_added_skip_and_xfail_are_flagged(self):
        self.edit("tests/test_codec.py", "    def test_layout", "    @unittest.skip('flaky')\n    def test_layout")
        self.assert_flags("skip-added")
        self.write("tests/test_more.py", "import pytest\n\n@pytest.mark.xfail\ndef test_x():\n    assert False\n")
        self.assert_flags("skip-added")

    def test_rust_ignore_and_lint_suppression_are_flagged(self):
        self.write("src/lib.rs", "#[test]\n#[ignore]\nfn gpu() {}\n#[allow(dead_code)]\nfn unused() {}\n")
        output = self.assert_flags("skip-added")
        self.assertIn(": suppression-added: ", output)

    def test_fail_open_ci_constructs_are_flagged(self):
        for line in ("        continue-on-error: true\n", "      - run: ./gate.sh || true\n",
                     "      - run: set +e\n"):
            with self.subTest(line=line.strip()):
                self.edit(".github/workflows/ci.yml", "      - run: python tools/lint.py\n",
                          "      - run: python tools/lint.py\n" + line)
                self.assert_flags("fail-open-ci")
                self.write(".github/workflows/ci.yml", BASE_WORKFLOW)
                self.base = self.commit()

    def test_hook_bypass_and_ci_test_filter_are_flagged(self):
        self.write("scripts/ship.sh", "git commit --no-verify -m wip\n")
        self.assert_flags("hook-bypass")
        self.edit(".github/workflows/ci.yml", "discover -s tests", "discover -s tests -k 'not layout'")
        self.assert_flags("test-filter")

    def test_amend_is_not_mistaken_for_no_verify(self):
        self.write("scripts/fix.sh", "git commit --amend -m fixup\n")
        self.commit()
        code, output = self.run_gate()
        self.assertEqual(code, 0, output)

    def test_lowered_threshold_is_flagged(self):
        self.edit(".coveragerc", "fail_under = 90", "fail_under = 60")
        self.assert_flags("threshold-changed")

    def test_removed_ci_step_and_checker_line_are_flagged(self):
        self.edit(".github/workflows/ci.yml", "      - run: python tools/lint.py\n", "")
        self.assert_flags("gate-line-removed")
        self.edit("tools/lint.py", "'no-todo', 'no-print'", "'no-print'")
        self.assert_flags("gate-line-removed", "--gate-path", "tools/lint.py")

    def test_checker_edit_without_gate_path_is_not_a_gate(self):
        self.edit("tools/lint.py", "'no-todo', 'no-print'", "'no-print'")
        self.commit()
        code, _ = self.run_gate()
        self.assertEqual(code, 0)

    def test_production_test_detection_is_flagged(self):
        self.edit("codec.py", "def pack(v):\n", "def pack(v):\n    if 'PYTEST_CURRENT_TEST' in os.environ:\n        return 2\n")
        self.assert_flags("test-detection")

    def test_complete_record_in_same_change_discloses(self):
        self.edit("tests/test_codec.py", "        self.assertEqual(pack(1), 0b10)\n", "        pack(1)\n")
        self.record("tests/test_codec.py", ["assertion-removed"])
        self.commit()
        code, output = self.run_gate()
        self.assertEqual(code, 0, output)
        self.assertIn("DISCLOSED tests/test_codec.py", output)

    def test_record_needs_every_field_and_matching_kind(self):
        self.edit("tests/test_codec.py", "        self.assertEqual(pack(1), 0b10)\n", "        pack(1)\n")
        self.record("tests/test_codec.py", ["assertion-removed"], reason="")
        output = self.assert_flags("assertion-removed")
        self.assertIn("RECORD-INVALID", output)
        self.record("tests/test_codec.py", ["skip-added"])
        self.assert_flags("assertion-removed")

    def test_record_from_an_earlier_change_does_not_cover_a_new_weakening(self):
        self.record("tests/*", ["assertion-removed"])
        self.base = self.commit()
        self.edit("tests/test_codec.py", "        self.assertEqual(pack(1), 0b10)\n", "        pack(1)\n")
        self.assert_flags("assertion-removed")

    def test_unknown_base_exits_two(self):
        code, output = self.run_gate("--head", "does-not-exist")
        self.assertEqual(code, 2, output)


if __name__ == "__main__":
    unittest.main()
