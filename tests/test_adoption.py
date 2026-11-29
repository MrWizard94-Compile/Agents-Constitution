from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch


SOURCE = Path(__file__).resolve().parents[1] / "tools" / "check-adoption.py"
spec = importlib.util.spec_from_file_location("wpai_adoption", SOURCE)
assert spec and spec.loader
ADOPTION = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ADOPTION)


class AdoptionCheckTests(unittest.TestCase):
    def test_native_jvm_and_shell_consumers_are_not_invisible_to_audit(self):
        for filesystem in (False, True):
            with self.subTest(filesystem=filesystem), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                if not filesystem:
                    self.make_repo(root)
                consumers = {
                    "main.rs": 'println!("Law: AGENTS Constitution/AGENTS.md + SOP.md");\n',
                    "Main.java": 'System.out.println("Read AGENTS Constitution/AGENTS.md");\n',
                    "main.cpp": 'puts("SOUL.md is law");\n',
                    "Program.cs": 'Console.WriteLine("Law: SOUL.md");\n',
                    "build.gradle": 'apply from: "AGENTS Constitution/verify.gradle"\n',
                    "start.sh": 'cat "AGENTS Constitution/AGENTS.md"\n',
                    "start.cmd": 'type "AGENTS Constitution\\AGENTS.md"\n',
                    "routes.go": 'const law = "AGENTS Constitution/AGENTS.md"\n',
                }
                for filename, body in consumers.items():
                    (root / filename).write_text(body, encoding="utf-8")
                findings = ADOPTION.inspect(root, filesystem=filesystem)
                for filename in consumers:
                    code = "ACTIVE_LEGACY_LAW" if filename in {"main.cpp", "Program.cs"} else "LEGACY_REFERENCE"
                    self.assertIn((code, filename, 1), findings)
                for filename in consumers:
                    (root / filename).write_text(
                        "Canonical: https://github.com/MrWizard94-Compile/Agents-Constitution\n",
                        encoding="utf-8",
                    )
                self.assertEqual(ADOPTION.inspect(root, filesystem=filesystem), [])

    def test_native_text_keeps_size_bounds_and_binary_artifacts_are_not_decoded(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            (root / "main.rs").write_text("AGENTS Constitution" * 10, encoding="utf-8")
            (root / "native.dll").write_bytes(b"\x00\xffAGENTS Constitution")
            with patch.object(ADOPTION, "MAX_TEXT_BYTES", 32):
                self.assertEqual(ADOPTION.inspect(root), [("TEXT_TOO_LARGE_UNCHECKED", "main.rs", 0)])

    def make_repo(self, root: Path) -> None:
        subprocess.run(["git", "init", "-q", str(root)], check=True)

    @contextmanager
    def directory_link(self, link: Path, target: Path):
        """Exercise real Windows junctions and POSIX directory symlinks."""
        if os.name == "nt":
            environment = dict(os.environ, WPAI_TEST_LINK=str(link), WPAI_TEST_TARGET=str(target))
            subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command",
                 "$ErrorActionPreference = 'Stop'; New-Item -ItemType Junction "
                 "-Path $env:WPAI_TEST_LINK -Target $env:WPAI_TEST_TARGET | Out-Null"],
                check=True, capture_output=True, env=environment,
            )
        else:
            link.symlink_to(target, target_is_directory=True)
        try:
            yield
        finally:
            # Remove only the fixture's link, never recurse into its target.
            if os.name == "nt":
                link.rmdir()
            else:
                link.unlink()

    def test_git_tracked_descendants_of_linked_directory_are_not_read(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root = parent / "repo"
            root.mkdir()
            self.make_repo(root)
            linked = root / "docs"
            nested = linked / "deep"
            nested.mkdir(parents=True)
            for filename in ("README.md", "SOUL.md", "deleted.md"):
                (nested / filename).write_text("AGENTS Constitution\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "docs"], check=True)
            outside = parent / "outside"
            linked.rename(outside)
            (outside / "deep" / "deleted.md").unlink()
            original_read = Path.read_text

            def guarded_read(path, *args, **kwargs):
                self.assertFalse(path.is_relative_to(linked), "scanner read through linked ancestor")
                return original_read(path, *args, **kwargs)

            with self.directory_link(linked, outside), patch.object(Path, "read_text", guarded_read):
                self.assertEqual(ADOPTION.inspect(root), [("LINKED_PATH_UNINSPECTED", "docs", 0)])
                result = subprocess.run(
                    [sys.executable, str(SOURCE), str(root)],
                    text=True, capture_output=True, check=False,
                )
                self.assertEqual(result.returncode, 1)
                self.assertIn("LINKED_PATH_UNINSPECTED: docs", result.stdout)
                self.assertNotIn("LEGACY_REFERENCE", result.stdout)
            self.assertEqual((outside / "deep" / "README.md").read_text(encoding="utf-8"), "AGENTS Constitution\n")

    def test_linked_root_is_rejected_before_git_or_filesystem_scan(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            target = parent / "target"
            target.mkdir()
            self.make_repo(target)
            nested = target / "nested"
            nested.mkdir()
            self.make_repo(nested)
            link = parent / "linked"
            with self.directory_link(link, target):
                for filesystem in (False, True):
                    for project in (link, link / "nested"):
                        with self.subTest(filesystem=filesystem, project=project.name):
                            with self.assertRaisesRegex(ValueError, "root must not be a link"):
                                ADOPTION.inspect(project, filesystem=filesystem)

    def test_ordinary_leaf_symlink_is_unresolved_coverage_not_a_clean_scan(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root = parent / "repo"
            root.mkdir()
            self.make_repo(root)
            outside = parent / "outside.md"
            outside.write_text("AGENTS Constitution\n", encoding="utf-8")
            link = root / "README.md"
            try:
                link.symlink_to(outside)
            except OSError as exc:
                self.skipTest(f"file symlink unavailable: {exc}")
            self.assertEqual(ADOPTION.inspect(root), [("LINKED_PATH_UNINSPECTED", "README.md", 0)])
            link.unlink()
            (root / "SOUL.md").symlink_to(outside)
            self.assertEqual(ADOPTION.inspect(root), [
                ("LINKED_PATH_UNINSPECTED", "SOUL.md", 0),
                ("RETIRED_SOUL_FILE", "SOUL.md", 0),
            ])

    def test_first_link_stops_before_descendant_metadata_and_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            linked = root / "linked"
            checked = []

            def link_metadata(path):
                checked.append(path)
                self.assertNotEqual(path, linked / "child.md", "queried metadata through a link")
                return path == linked

            with patch.object(ADOPTION, "is_link_or_reparse", link_metadata):
                self.assertEqual(ADOPTION.first_link(root, linked / "child.md"), linked)
                self.assertEqual(checked, [root, linked])
                with self.assertRaises(ValueError):
                    ADOPTION.first_link(root, root / ".." / "outside.md")
                with self.assertRaises(ValueError):
                    ADOPTION.first_link(root, root.parent / "outside.md")

    def test_accepts_canonical_url_without_confusing_old_repo_slug_with_skill(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            (root / "AGENTS.md").write_text(
                "Canonical: https://github.com/MrWizard94-Compile/Agents-Constitution\n"
                "Use wpai-constitution from a pinned SHA.\n", encoding="utf-8",
            )
            subprocess.run(["git", "-C", str(root), "add", "AGENTS.md"], check=True)
            self.assertEqual(ADOPTION.inspect(root), [])

    def test_detects_old_pack_and_ci_consumer(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            old_pack = root / "AGENTS Constitution"
            old_pack.mkdir()
            (old_pack / "AGENTS.md").write_text("old law", encoding="utf-8")
            workflow = root / ".github" / "workflows" / "ci.yml"
            workflow.parent.mkdir(parents=True)
            workflow.write_text('run: pwsh -File "AGENTS Constitution/tools/verify-pack.ps1"\n', encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
            codes = [code for code, _, _ in ADOPTION.inspect(root)]
            self.assertIn("OLD_PACK_DIRECTORY", codes)
            self.assertIn("LEGACY_REFERENCE", codes)

    def test_detects_untracked_full_soul_without_following_links(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            (root / "SOUL.md").write_text(
                "# SOUL.md — The Constitution of an AI Empire\n## 40. Constitutional Integrity\n",
                encoding="utf-8",
            )
            codes = [code for code, _, _ in ADOPTION.inspect(root)]
            self.assertIn("FULL_SOUL_COPY", codes)

    def test_detects_retired_pointer_and_pre_pack_backups_by_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            (root / "SOUL.md").write_text("# SOUL.md — Superseded\n", encoding="utf-8")
            (root / "SOULv2.0.0.md").write_text("# Prior law\n", encoding="utf-8")
            legacy = root / ".claude" / "SOUL.md.legacy-pre-pack-20260727-205752"
            legacy.parent.mkdir()
            legacy.write_text("# SOUL.md — Claude Code Constitution\n", encoding="utf-8")
            old_agents = root / "AGENTS.md.legacy-pre-pack-20260727-205752"
            old_agents.write_text("# SOUL.md — Constitution\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
            findings = ADOPTION.inspect(root)
            self.assertIn(("RETIRED_SOUL_FILE", "SOUL.md", 0), findings)
            self.assertIn(("RETIRED_SOUL_FILE", "SOULv2.0.0.md", 0), findings)
            self.assertIn(("RETIRED_LAW_BACKUP", ".claude/SOUL.md.legacy-pre-pack-20260727-205752", 0), findings)
            self.assertIn(("RETIRED_LAW_BACKUP", "AGENTS.md.legacy-pre-pack-20260727-205752", 0), findings)

    def test_detects_ignored_agent_artifacts_without_crawling_ignored_dependencies(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            (root / ".gitignore").write_text(
                "/.agents/\n/.claude/\n/.codex/\n/.grok/\n/node_modules/\n"
                "/SOUL.md.legacy-pre-pack-local\n", encoding="utf-8",
            )
            for directory, filename in (
                (".agents", "SOUL.md"),
                (".claude", "SOUL.md.legacy-pre-pack-20260727-205752"),
                (".codex", "SOUL-v2.md"),
            ):
                target = root / directory / filename
                target.parent.mkdir()
                target.write_text("historical pointer\n", encoding="utf-8")
            old_pack = root / ".grok" / "AGENTS Constitution"
            old_pack.mkdir(parents=True)
            (old_pack / "PACK.md").write_text("old pack\n", encoding="utf-8")
            (root / ".claude" / "AGENTS.md").write_text(
                "Load ../../AGENTS Constitution/AGENTS.md\n", encoding="utf-8",
            )
            (root / "SOUL.md.legacy-pre-pack-local").write_text("old root copy\n", encoding="utf-8")
            unrelated = root / "node_modules" / "SOUL.md"
            unrelated.parent.mkdir()
            unrelated.write_text("third-party file\n", encoding="utf-8")

            findings = ADOPTION.inspect(root)
            self.assertIn(("RETIRED_SOUL_FILE", ".agents/SOUL.md", 0), findings)
            self.assertIn(("RETIRED_LAW_BACKUP", ".claude/SOUL.md.legacy-pre-pack-20260727-205752", 0), findings)
            self.assertIn(("RETIRED_SOUL_FILE", ".codex/SOUL-v2.md", 0), findings)
            self.assertIn(("OLD_PACK_DIRECTORY", ".grok/AGENTS Constitution", 0), findings)
            self.assertIn(("LEGACY_REFERENCE", ".claude/AGENTS.md", 1), findings)
            self.assertIn(("RETIRED_LAW_BACKUP", "SOUL.md.legacy-pre-pack-local", 0), findings)
            self.assertFalse(any(path == "node_modules/SOUL.md" for _, path, _ in findings))

    def test_detects_ignored_antigravity_and_gemini_surfaces_without_crawling_runtime_caches(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root = parent / "repo"
            outside = parent / "outside"
            root.mkdir()
            outside.mkdir()
            self.make_repo(root)
            (root / ".gitignore").write_text(
                "/.agents/\n/.agent/\n/_agents/\n/_agent/\n/.gemini/\n"
                "/GEMINI.md.legacy-pre-pack-local\n/CLAUDE.md.legacy-pre-pack-local\n",
                encoding="utf-8",
            )
            for relative, body in (
                (".gemini/GEMINI.md", "Law: SOUL.md\n"),
                (".agents/GEMINI.md", "Load skills/agents-constitution\n"),
                (".agent/AGENTS Constitution/PACK.md", "old pack\n"),
                ("_agents/SOUL.md", "retired soul\n"),
                ("_agent/GEMINI.md.legacy-pre-pack-20261129", "pre-pack gemini backup\n"),
                ("GEMINI.md.legacy-pre-pack-local", "root gemini backup\n"),
                ("CLAUDE.md.legacy-pre-pack-local", "root claude backup\n"),
                (".gemini/sandbox/SOUL.md", "runtime sandbox cache\n"),
                (".gemini/antigravity-cli/brain/notes.md", "AGENTS Constitution\n"),
            ):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(body, encoding="utf-8")

            findings = ADOPTION.inspect(root)
            self.assertIn(("ACTIVE_LEGACY_LAW", ".gemini/GEMINI.md", 1), findings)
            self.assertIn(("LEGACY_REFERENCE", ".agents/GEMINI.md", 1), findings)
            self.assertIn(("OLD_PACK_DIRECTORY", ".agent/AGENTS Constitution", 0), findings)
            self.assertIn(("RETIRED_SOUL_FILE", "_agents/SOUL.md", 0), findings)
            self.assertIn(("RETIRED_LAW_BACKUP", "_agent/GEMINI.md.legacy-pre-pack-20261129", 0), findings)
            self.assertIn(("RETIRED_LAW_BACKUP", "GEMINI.md.legacy-pre-pack-local", 0), findings)
            self.assertIn(("RETIRED_LAW_BACKUP", "CLAUDE.md.legacy-pre-pack-local", 0), findings)
            self.assertFalse(any(path.startswith(".gemini/sandbox/") for _, path, _ in findings))
            self.assertFalse(any(path.startswith(".gemini/antigravity-cli/") for _, path, _ in findings))

            (root / "_agent" / "GEMINI.md.legacy-pre-pack-20261129").unlink()
            (root / "_agent").rmdir()
            (outside / "GEMINI.md").write_text("Law: SOUL.md\n", encoding="utf-8")
            with self.directory_link(root / "_agent", outside):
                linked_findings = ADOPTION.inspect(root)
            self.assertIn(("AGENT_DIR_SYMLINK_UNINSPECTED", "_agent", 0), linked_findings)
            self.assertNotIn(("ACTIVE_LEGACY_LAW", "_agent/GEMINI.md", 1), linked_findings)

    def test_explicit_filesystem_mode_audits_ignored_subproject_and_built_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            self.make_repo(parent)
            (parent / ".gitignore").write_text("/app/\n", encoding="utf-8")
            project = parent / "app"
            project.mkdir()
            (project / "AGENTS.md").write_text(
                "Canonical: https://github.com/MrWizard94-Compile/Agents-Constitution\n",
                encoding="utf-8",
            )
            for directory in ("src", "dist", "node_modules", "nested/AGENTS Constitution"):
                (project / directory).mkdir(parents=True)
            (project / "src" / "intake.ts").write_text("Load AGENTS Constitution/AGENTS.md\n", encoding="utf-8")
            (project / "dist" / "intake.js").write_text("Load AGENTS Constitution/AGENTS.md\n", encoding="utf-8")
            (project / "node_modules" / "SOUL.md").write_text("vendor copy\n", encoding="utf-8")
            (project / "nested" / "AGENTS Constitution" / "PACK.md").write_text("old pack\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Git repository root"):
                ADOPTION.inspect(project)
            findings = ADOPTION.inspect(project, filesystem=True)
            self.assertIn(("LEGACY_REFERENCE", "src/intake.ts", 1), findings)
            self.assertIn(("LEGACY_REFERENCE", "dist/intake.js", 1), findings)
            self.assertIn(("OLD_PACK_DIRECTORY", "nested/AGENTS Constitution", 0), findings)
            self.assertFalse(any("node_modules" in path for _, path, _ in findings))

            result = subprocess.run(
                [sys.executable, str(SOURCE), str(project), "--filesystem"],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("dist/intake.js", result.stdout)

    def test_filesystem_mode_can_pass_clean_ignored_project_without_git(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "AGENTS.md").write_text(
                "Canonical: https://github.com/MrWizard94-Compile/Agents-Constitution\n",
                encoding="utf-8",
            )
            vendor = root / "node_modules"
            vendor.mkdir()
            (vendor / "SOUL.md").write_text("third-party data\n", encoding="utf-8")
            self.assertEqual(ADOPTION.inspect(root, filesystem=True), [])
            result = subprocess.run(
                [sys.executable, str(SOURCE), str(root), "--filesystem"],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0)
            self.assertIn("first-party filesystem", result.stdout)

    def test_filesystem_mode_reports_links_and_nested_repositories(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root = parent / "project"
            outside = parent / "outside"
            root.mkdir()
            outside.mkdir()
            (outside / "SOUL.md").write_text("outside law\n", encoding="utf-8")
            nested = root / "nested"
            nested.mkdir()
            (nested / ".git").mkdir()
            (nested / "SOUL.md").write_text("separate repository\n", encoding="utf-8")
            findings = ADOPTION.inspect(root, filesystem=True)
            self.assertIn(("NESTED_GIT_REPOSITORY_UNINSPECTED", "nested", 0), findings)
            try:
                (root / "linked").symlink_to(outside, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"directory symlink unavailable: {exc}")
            findings = ADOPTION.inspect(root, filesystem=True)
            self.assertIn(("LINKED_PATH_UNINSPECTED", "linked", 0), findings)
            self.assertNotIn(("RETIRED_SOUL_FILE", "linked/SOUL.md", 0), findings)
            self.assertNotIn(("RETIRED_SOUL_FILE", "nested/SOUL.md", 0), findings)
            with self.assertRaisesRegex(ValueError, "root must not be a link"):
                ADOPTION.inspect(root / "linked", filesystem=True)

    def test_filesystem_mode_limit_never_returns_a_false_pass(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ("one.md", "two.md", "three.md"):
                (root / name).write_text("clean\n", encoding="utf-8")
            with patch.object(ADOPTION, "MAX_FILESYSTEM_ENTRIES", 2):
                with self.assertRaisesRegex(ValueError, "scan limit reached"):
                    ADOPTION.inspect(root, filesystem=True)

    def test_linked_agent_directory_is_reported_without_reading_target(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            outside = Path(temporary) / "outside"
            root.mkdir()
            outside.mkdir()
            self.make_repo(root)
            (root / ".gitignore").write_text("/.claude/\n", encoding="utf-8")
            (outside / "SOUL.md").write_text("outside law\n", encoding="utf-8")
            try:
                (root / ".claude").symlink_to(outside, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"directory symlink unavailable: {exc}")
            findings = ADOPTION.inspect(root)
            self.assertIn(("AGENT_DIR_SYMLINK_UNINSPECTED", ".claude", 0), findings)
            self.assertNotIn(("RETIRED_SOUL_FILE", ".claude/SOUL.md", 0), findings)

    def test_detects_active_soul_law_reference_without_flagging_history(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            (root / "README.md").write_text(
                "**Law:** `SOUL.md`\n"
                "SOUL.md is law.\n"
                "The retired SOUL.md copy is not active law.\n",
                encoding="utf-8",
            )
            findings = ADOPTION.inspect(root)
            self.assertIn(("ACTIVE_LEGACY_LAW", "README.md", 1), findings)
            self.assertIn(("ACTIVE_LEGACY_LAW", "README.md", 2), findings)
            self.assertNotIn(("ACTIVE_LEGACY_LAW", "README.md", 3), findings)

    def test_deleted_tracked_soul_file_is_not_a_retained_artifact(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            retired = root / "SOUL.md"
            retired.write_text("# Former pointer\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "SOUL.md"], check=True)
            retired.unlink()
            self.assertEqual(ADOPTION.inspect(root), [])

    def test_empty_retired_directory_is_not_shadow_law(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            (root / "AGENTS Constitution" / "docs" / "migration").mkdir(parents=True)
            self.assertEqual(ADOPTION.inspect(root), [])

    def test_detects_legacy_storage_sent_to_runtime_prompt(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            source = root / "src" / "chat.ts"
            source.parent.mkdir()
            source.write_text(
                "const soul = localStorage.getItem('soul_config');\n"
                "const systemPrompt = `Bound by this constitution: ${soul}`;\n"
                "engine.chat.completions.create({messages: [{role: 'system', content: systemPrompt}]});\n",
                encoding="utf-8",
            )
            findings = ADOPTION.inspect(root)
            self.assertIn(("ACTIVE_LEGACY_PROMPT", "src/chat.ts", 1), findings)

    def test_allows_explicit_historical_recovery_and_inert_legacy_export(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            (root / "README.md").write_text(
                "Historical recovery (not active law): `git show " + "a" * 40 + ":public/SOULv2.0.0.md`\n",
                encoding="utf-8",
            )
            source = root / "src" / "persona.ts"
            source.parent.mkdir()
            source.write_text("export const legacyDraft = localStorage.getItem('soul_config');\n", encoding="utf-8")
            self.assertEqual(ADOPTION.inspect(root), [])

    def test_requires_literal_commit_pin_for_canonical_workflow_checkout(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            workflow = root / ".github" / "workflows" / "ci.yml"
            workflow.parent.mkdir(parents=True)
            workflow.write_text(
                "jobs:\n  verify:\n    steps:\n"
                "      - uses: actions/checkout@v4\n"
                "        with:\n          repository: MrWizard94-Compile/Agents-Constitution\n"
                "          ref: main\n"
                "      - uses: actions/checkout@v4\n"
                "        with:\n          ref: " + "a" * 40 + "\n",
                encoding="utf-8",
            )
            self.assertIn(("UNPINNED_CANONICAL_CHECKOUT", ".github/workflows/ci.yml", 6), ADOPTION.inspect(root))
            workflow.write_text(workflow.read_text(encoding="utf-8").replace("          ref: main\n", ""), encoding="utf-8")
            self.assertIn(("UNPINNED_CANONICAL_CHECKOUT", ".github/workflows/ci.yml", 6), ADOPTION.inspect(root))
            workflow.write_text(workflow.read_text(encoding="utf-8").replace("          repository: MrWizard94-Compile/Agents-Constitution\n", "          repository: MrWizard94-Compile/Agents-Constitution\n          ref: ${{ env.CONSTITUTION_REF }}\n"), encoding="utf-8")
            self.assertIn(("UNPINNED_CANONICAL_CHECKOUT", ".github/workflows/ci.yml", 6), ADOPTION.inspect(root))
            workflow.write_text(workflow.read_text(encoding="utf-8").replace("ref: ${{ env.CONSTITUTION_REF }}", "ref: " + "b" * 40), encoding="utf-8")
            self.assertEqual(ADOPTION.inspect(root), [])

    def test_detects_floating_canonical_raw_url_only_in_workflows(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_repo(root)
            url = "https://raw.githubusercontent.com/MrWizard94-Compile/Agents-Constitution/main/SKILL.md"
            (root / "README.md").write_text(url + "\n", encoding="utf-8")
            workflow = root / ".github" / "workflows" / "ci.yml"
            workflow.parent.mkdir(parents=True)
            workflow.write_text("run: curl " + url + "\n", encoding="utf-8")
            self.assertEqual(ADOPTION.inspect(root), [("FLOATING_CANONICAL_URL", ".github/workflows/ci.yml", 1)])


if __name__ == "__main__":
    unittest.main()
