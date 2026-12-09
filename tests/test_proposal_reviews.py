from __future__ import annotations

import contextlib
import importlib.util
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    assert spec and spec.loader
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


REGISTER = module("proposal_register", "tools/check-proposals.py")
VALIDATOR = module("reviewed_source", "tools/validate-source.py")
BASE = "c5331af55d3aadf30633c96ae2404845ec830723"
SHA_RE = re.compile(r"[0-9a-f]{40}\Z")


class MissingPinnedCommit(RuntimeError):
    """A pinned historical commit could not be obtained.

    This is an unmet prerequisite, never a content regression.
    """


def git_run(repo, *args, check=False, timeout=120):
    return subprocess.run(["git", "-C", str(repo), *args], check=check,
                          capture_output=True, timeout=timeout)


def has_commit(repo, commit):
    # `git show <sha>:<path>` words a missing commit as a missing path, so probe the commit itself.
    return git_run(repo, "cat-file", "-e", f"{commit}^{{commit}}").returncode == 0


@contextlib.contextmanager
def pinned_repository(commit, root=ROOT, source=None):
    """Yield a repository that contains `commit` so a pinned object can be read (TEST-PARITY-001).

    A full-history checkout is used in place and never fetches. A shallow checkout, the
    form hosted agent sessions provide, lacks the commit, so exactly that full SHA is
    fetched with --depth=1 into a disposable bare repository; the caller's clone, refs
    and shallow boundary stay unchanged. An unobtainable commit fails closed and names
    the SHA, so a missing prerequisite is not mistaken for a content regression.
    """
    if not SHA_RE.fullmatch(commit):
        raise ValueError("pinned commit must be a full lowercase SHA-1")
    if has_commit(root, commit):
        yield Path(root)
        return
    if source is None:
        source = json.loads((Path(root) / "SOURCE.json").read_text(encoding="utf-8"))["canonical_url"]
    if str(source).startswith("-"):
        raise ValueError("pinned source must not look like a Git option")
    with tempfile.TemporaryDirectory() as folder:
        try:
            fetched = (git_run(folder, "init", "--bare", "--quiet").returncode == 0
                       and git_run(folder, "fetch", "--quiet", "--no-tags", "--depth=1",
                                   source, commit).returncode == 0
                       and has_commit(folder, commit))
        except subprocess.TimeoutExpired:
            fetched = False
        if not fetched:
            raise MissingPinnedCommit(
                f"pinned commit {commit} is not in this checkout and could not be fetched from "
                f"{source}: an unmet prerequisite, not a content regression; supply it with "
                f"`git fetch --depth=1 origin {commit}`")
        yield Path(folder)


def pinned_blob(repo, commit, relative):
    return git_run(repo, "show", f"{commit}:{relative}", check=True).stdout


class ProposalRegisterTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.addCleanup(self.temporary.cleanup)
        for relative in ("AGENTS.md", "SOP.md", "governance/EVOLUTION.md", "SOURCE.json",
                         "law/ENGINEERING.md", "law/OPERATIONS.md", "law/SECURITY.md",
                         "law/COLLABORATION.md", "law/SPECIALIST.md"):
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, target)
        self.data = json.loads((ROOT / "evolution/proposals/manifest.json").read_text())
        self.data["entries"] = [next(e for e in self.data["entries"] if e["kind"] == "public-patch")]
        self.entry = self.data["entries"][0]
        target = self.root / "evolution/proposals" / self.entry["patch"]
        target.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / "evolution/proposals" / self.entry["patch"], target)
        self.save()

    def save(self):
        (self.root / "evolution/proposals/manifest.json").write_text(json.dumps(self.data), encoding="utf-8")

    def test_valid_evidence_and_visible_pending_have_different_completion_results(self):
        self.assertEqual(REGISTER.check(self.root, True), ([], {"incorporated": 1}))
        self.entry["status"] = "pending"
        self.save()
        self.assertEqual(REGISTER.check(self.root), ([], {"pending": 1}))
        errors, counts = REGISTER.check(self.root, True)
        self.assertEqual(counts, {"pending": 1})
        self.assertIn("1 unresolved proposal(s) remain", errors)

    def test_rejected_resolves_and_unknown_dispositions_still_fail(self):
        self.entry["status"] = "rejected"
        self.save()
        self.assertEqual(REGISTER.check(self.root, True), ([], {"rejected": 1}))
        for status in ("deferred", "missing", "Rejected"):
            with self.subTest(status=status):
                self.entry["status"] = status
                self.save()
                self.assertIn(f"{self.entry['id']}: invalid decision status", REGISTER.check(self.root)[0])

    def test_sop_canonical_home_can_resolve_a_proposal(self):
        self.entry["rule_ids"] = ["SOP-EXEC-001"]
        self.save()
        self.assertEqual(REGISTER.check(self.root, True), ([], {"incorporated": 1}))

    def test_corrupt_bytes_false_digest_or_unregistered_archive_file_fails(self):
        target = self.root / "evolution/proposals" / self.entry["patch"]
        original = target.read_bytes()
        target.write_bytes(original + b"corruption")
        self.assertTrue(REGISTER.check(self.root)[0])
        target.write_bytes(original)
        self.entry["sha256"] = "0" * 64
        self.save()
        self.assertTrue(REGISTER.check(self.root)[0])
        self.entry["sha256"] = json.loads((ROOT / "evolution/proposals/manifest.json").read_text())["entries"][0]["sha256"]
        self.save()
        (target.parent / "orphan.patch").write_text("unregistered")
        self.assertIn("archive contains missing or unregistered evidence", REGISTER.check(self.root)[0])

    def test_absolute_traversal_duplicate_and_mismatched_patch_paths_fail(self):
        original = self.entry["patch"]
        for path in ("../secret.patch", "/outside.patch", "archive/000000000000.patch", "archive/nested/file.patch"):
            with self.subTest(path=path):
                self.entry["patch"] = path
                self.save()
                self.assertTrue(REGISTER.check(self.root)[0])
        self.entry["patch"] = original
        other = dict(self.entry, id="another-id")
        self.data["entries"].append(other)
        self.save()
        self.assertTrue(REGISTER.check(self.root)[0])

    def test_linked_evidence_is_rejected_without_reading_target(self):
        # Model the platform's link classification at the file boundary; no
        # privileged Windows symlink creation or real outside read is needed.
        original = Path.is_symlink
        def linked(path):
            return path.name.endswith(".patch") or original(path)
        with patch.object(Path, "is_symlink", linked):
            errors, _ = REGISTER.check(self.root)
        self.assertTrue(any("linked evidence" in e for e in errors), errors)

    def test_missing_reason_bad_home_status_and_duplicate_identity_fail(self):
        original = dict(self.entry)
        for field, value in (("reason", ""), ("rule_ids", ["MISSING-HOME-001"]),
                             ("status", "accepted-because-archived"), ("commit", "short"),
                             ("parent", "unknown"), ("original_prs", [True])):
            with self.subTest(field=field):
                self.entry.clear()
                self.entry.update(original, **{field: value})
                self.save()
                self.assertTrue(REGISTER.check(self.root)[0])
        self.entry.clear()
        self.entry.update(original)
        self.data["entries"].append(dict(original))
        self.save()
        self.assertIn("proposal IDs must be valid and unique", REGISTER.check(self.root)[0])

    def test_private_raw_patch_and_unsupported_historical_closure_fail(self):
        self.entry.update(kind="local-proposal", private_recovery=True)
        self.save()
        self.assertTrue(any("private raw patch" in e for e in REGISTER.check(self.root)[0]))
        self.entry.update(kind="historical-pr", original_prs=[])
        self.save()
        self.assertTrue(any("must name its PR" in e for e in REGISTER.check(self.root)[0]))

    def test_invalid_json_duplicate_keys_and_mirror_exposure_fail_closed(self):
        manifest = self.root / "evolution/proposals/manifest.json"
        for content in ('{"schema": 2, "schema": 2}', '[]', '{broken'):
            with self.subTest(content=content):
                manifest.write_text(content)
                self.assertTrue(REGISTER.check(self.root)[0])
        self.save()
        source = self.root / "SOURCE.json"
        data = json.loads(source.read_text())
        data["mirror_files"].append("evolution/proposals/manifest.json")
        source.write_text(json.dumps(data))
        self.assertIn("proposal evidence must remain outside binding law mirrors", REGISTER.check(self.root)[0])
        source.write_text('[]')
        self.assertTrue(REGISTER.check(self.root)[0])

    def test_unavailable_oversized_evidence_and_future_resolution_fail(self):
        self.data["resolution_version"] = "999.0.0"
        self.save()
        self.assertIn("resolution version cannot be newer than its containing source", REGISTER.check(self.root)[0])
        target = self.root / "evolution/proposals" / self.entry["patch"]
        target.write_bytes(b"x" * 1_000_001)
        self.assertTrue(REGISTER.check(self.root)[0])
        target.unlink()
        self.assertTrue(REGISTER.check(self.root)[0])

    def test_current_register_and_original_git_archive_have_independent_provenance(self):
        self.assertEqual(REGISTER.check(ROOT)[0], [])
        with pinned_repository(BASE) as repo:
            def blob(relative):
                return pinned_blob(repo, BASE, relative)
            original = json.loads(blob("evolution/pending/manifest.json"))
            current = json.loads((ROOT / "evolution/proposals/manifest.json").read_text())
            by_commit = {e["commit"]: e for e in current["entries"] if e["kind"] == "public-patch"}
            self.assertEqual(len(original["entries"]), 9)
            for entry in original["entries"]:
                with self.subTest(commit=entry["commit"]):
                    reviewed = by_commit[entry["commit"]]
                    self.assertEqual(reviewed["parent"], entry["parent"])
                    self.assertEqual(reviewed["sha256"], entry["sha256"])
                    self.assertEqual((ROOT / "evolution/proposals" / reviewed["patch"]).read_bytes(),
                                     blob("evolution/pending/" + entry["patch"]))

    def test_all_reviewed_local_variants_and_historical_closures_remain_traceable(self):
        data = json.loads((ROOT / "evolution/proposals/manifest.json").read_text())
        by_id = {entry["id"]: entry for entry in data["entries"]}
        expected = {
            "local-5a95b5e85396": "incorporated", "local-complete-file-repair": "incorporated",
            "local-f8bb2b75e764": "superseded", "local-b62e221cf894": "superseded",
            "historical-pr-5": "covered", "historical-pr-7": "obsolete",
            "historical-pr-9": "obsolete", "historical-pr-10": "covered",
        }
        for identity, status in expected.items():
            with self.subTest(identity=identity):
                self.assertIn(identity, by_id)
                self.assertEqual(by_id[identity]["status"], status)
                self.assertTrue(by_id[identity]["reason"])
                self.assertTrue(by_id[identity]["rule_ids"])


IDENTITY = ("-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false")
PINNED_BYTES = b'{"entries": 9}\n'


def commit_file(repo, name, payload):
    (repo / name).write_bytes(payload)
    for step in (("add", name), ("commit", "-q", "-m", name)):
        subprocess.run(["git", *IDENTITY, "-C", str(repo), *step], check=True, capture_output=True)
    return git_run(repo, "rev-parse", "HEAD", check=True).stdout.decode().strip()


class PinnedRepositoryTests(unittest.TestCase):
    """TEST-PARITY-001: a history-pinned oracle works from a shallow checkout or fails closed."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        base = Path(self.temporary.name)
        self.history = base / "history"          # full history: holds the pinned commit
        self.shallow = base / "shallow"          # a checkout that lacks the pinned commit
        self.remote = base / "remote.git"        # serves the pinned commit by SHA
        self.empty = base / "empty.git"          # reachable remote that lacks it
        for folder in (self.history, self.shallow):
            folder.mkdir()
            subprocess.run(["git", "-C", str(folder), "init", "-q"], check=True, capture_output=True)
        self.commit = commit_file(self.history, "pinned.json", PINNED_BYTES)
        commit_file(self.shallow, "other.txt", b"unrelated\n")
        subprocess.run(["git", "-C", str(base), "clone", "-q", "--bare", str(self.history), str(self.remote)],
                       check=True, capture_output=True)
        git_run(self.remote, "config", "uploadpack.allowAnySHA1InWant", "true", check=True)
        subprocess.run(["git", "-C", str(base), "init", "-q", "--bare", str(self.empty)],
                       check=True, capture_output=True)

    def test_full_history_checkout_reads_in_place_and_never_fetches(self):
        unusable = str(Path(self.temporary.name) / "does-not-exist")  # any fetch attempt would fail closed
        with pinned_repository(self.commit, root=self.history, source=unusable) as repo:
            self.assertEqual(repo, self.history)
            self.assertEqual(pinned_blob(repo, self.commit, "pinned.json"), PINNED_BYTES)

    def test_shallow_checkout_fetches_only_the_pinned_commit_and_stays_untouched(self):
        refs = git_run(self.shallow, "for-each-ref", check=True).stdout
        head = git_run(self.shallow, "rev-parse", "HEAD", check=True).stdout
        self.assertFalse(has_commit(self.shallow, self.commit))
        with pinned_repository(self.commit, root=self.shallow, source=str(self.remote)) as repo:
            self.assertNotEqual(repo, self.shallow)
            self.assertEqual(pinned_blob(repo, self.commit, "pinned.json"), PINNED_BYTES)
        self.assertFalse(repo.exists(), "the disposable repository must be removed")
        self.assertFalse(has_commit(self.shallow, self.commit))
        self.assertEqual(git_run(self.shallow, "for-each-ref", check=True).stdout, refs)
        self.assertEqual(git_run(self.shallow, "rev-parse", "HEAD", check=True).stdout, head)
        self.assertFalse((self.shallow / ".git" / "shallow").exists())

    def test_unobtainable_commit_fails_closed_naming_the_sha_and_the_remedy(self):
        with self.assertRaises(MissingPinnedCommit) as caught:
            with pinned_repository(self.commit, root=self.shallow, source=str(self.empty)):
                self.fail("must not yield a repository that lacks the pinned commit")
        for expected in (self.commit, "unmet prerequisite", "not a content regression", "git fetch --depth=1"):
            self.assertIn(expected, str(caught.exception))

    def test_present_commit_lacking_the_path_is_a_content_failure_not_a_missing_prerequisite(self):
        for root in (self.history, self.shallow):
            with self.subTest(root=root.name):
                with pinned_repository(self.commit, root=root, source=str(self.remote)) as repo:
                    with self.assertRaises(subprocess.CalledProcessError):
                        pinned_blob(repo, self.commit, "absent.json")

    def test_malformed_pins_and_option_like_sources_are_rejected_before_git_runs(self):
        for pin in ("", "HEAD", self.commit[:12], self.commit.upper(), "--upload-pack=evil"):
            with self.subTest(pin=pin), self.assertRaises(ValueError):
                with pinned_repository(pin, root=self.history):
                    pass
        with self.assertRaises(ValueError):
            with pinned_repository(self.commit, root=self.shallow, source="--upload-pack=evil"):
                pass


class ReviewedEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "source"
        self.addCleanup(self.temporary.cleanup)
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(".git", ".local-audit", "__pycache__"))

    def test_current_source_and_reflowed_prose_keep_reviewed_contracts(self):
        self.assertEqual(VALIDATOR.reviewed_evidence_contract_errors(self.root), [])
        for relative in ("law/ENGINEERING.md", "law/OPERATIONS.md", "law/COLLABORATION.md", "law/SPECIALIST.md", "SOP.md"):
            target = self.root / relative
            target.write_text(target.read_text().upper().replace("NAMED QUANTITY THROUGH", "NAMED\nQUANTITY THROUGH"))
        self.assertEqual(VALIDATOR.reviewed_evidence_contract_errors(self.root), [])

    def test_removing_each_distinct_evidence_boundary_fails(self):
        mutations = (
            ("ENGINEERING", "project-owned compile tasks", "ENG-STACK-001"),
            ("ENGINEERING", "positive repair marker", "ENG-FW-001"),
            ("ENGINEERING", "absent-or-zero payload buffer", "TEST-QUALITY-001"),
            ("ENGINEERING", "round-trips the declared cell count", "TEST-QUALITY-001"),
            ("ENGINEERING", "without sliding", "TEST-QUALITY-001"),
            ("ENGINEERING", "independent outward-winding oracle", "TEST-QUALITY-001"),
            ("OPERATIONS", "only in combination", "VCS-INTEG-001"),
            ("OPERATIONS", "another path does not satisfy the action", "MIG-VERIFY-001"),
            ("OPERATIONS", "intentionally authorized deletion", "OPS-DEL-002"),
            ("OPERATIONS", "do not treat the approval record as that observation", "REL-HARDEN-001"),
            ("COLLABORATION", "each worker's delta", "AI-COORD-002"),
            ("COLLABORATION", "immutable integrated candidate", "AI-COORD-003"),
            ("SPECIALIST", "inactive consumer joining later", "LOW-RISK-001"),
        )
        for home, phrase, rule in mutations:
            with self.subTest(phrase=phrase):
                target = self.root / "law" / (home + ".md")
                original = target.read_text()
                needle = r"\s+".join(re.escape(word) for word in phrase.split())
                mutated, count = re.subn(needle, "removed evidence", original, count=1)
                self.assertEqual(count, 1, "the complete semantic clause must actually be removed")
                target.write_text(mutated)
                self.assertIn(f"{rule} reviewed safeguard missing: {phrase}",
                              VALIDATOR.reviewed_evidence_contract_errors(self.root))
                target.write_text(original)

    def test_guard_cannot_borrow_missing_clause_from_another_section_or_archive(self):
        target = self.root / "law/ENGINEERING.md"
        text = target.read_text().replace("without sliding", "with proxy evidence")
        target.write_text(text + "\n## Historical note\nwithout sliding\n")
        self.assertIn("TEST-QUALITY-001 reviewed safeguard missing: without sliding",
                      VALIDATOR.reviewed_evidence_contract_errors(self.root))

    def test_missing_home_and_sop_routes_fail(self):
        target = self.root / "law/OPERATIONS.md"
        target.write_text(target.read_text().replace("### VCS-INTEG-001", "### Removed rule"))
        sop = self.root / "SOP.md"
        sop.write_text(sop.read_text().replace("REL-HARDEN-001", "REMOVED-RULE"))
        errors = VALIDATOR.reviewed_evidence_contract_errors(self.root)
        self.assertIn("VCS-INTEG-001 reviewed evidence home missing", errors)
        self.assertIn("SOP.md missing reviewed evidence route: REL-HARDEN-001", errors)

    def test_full_source_validator_rejects_a_removed_reviewed_clause(self):
        self.assertEqual(VALIDATOR.validate(self.root), [])
        target = self.root / "law/OPERATIONS.md"
        target.write_text(target.read_text().replace("another path does not satisfy the action", "a sibling log is enough"))
        self.assertIn("MIG-VERIFY-001 reviewed safeguard missing: another path does not satisfy the action",
                      VALIDATOR.validate(self.root))


if __name__ == "__main__":
    unittest.main()
