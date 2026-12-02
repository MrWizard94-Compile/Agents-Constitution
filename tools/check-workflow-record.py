#!/usr/bin/env python3
"""Validate a SOP record and independently fetch scoped Git evidence at completion.

Exit 0: internally consistent record (not proof of compliance). Exit 1: invalid
record or unmet requested completion. Exit 2: unreadable/invalid JSON input.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from urllib.request import urlopen
from pathlib import Path

KINDS = {"analysis", "review", "source", "package", "install", "runtime",
         "physical", "authorization", "publication"}
MAX_BYTES = 1_000_000


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def check(record: object, require_complete: bool = False) -> list[str]:
    errors: list[str] = []

    def text(value):
        return isinstance(value, str) and bool(value.strip()) and len(value) <= 10_000

    def fields(value, names, label):
        if not isinstance(value, dict) or set(value) != set(names.split()):
            errors.append(f"{label}: exact required fields missing or unknown fields present")
            return False
        return True

    def rows(value, label):
        if not isinstance(value, list) or len(value) > 1000:
            errors.append(f"{label}: bounded list required")
            return []
        return value

    required = "schema invocation law_sha scope publication_mode candidate claim stages acceptance section0 evidence evolution self_audit remaining"
    if isinstance(record, dict) and "publication" in record:
        required += " publication"
    if not fields(record, required, "record"):
        return errors
    if type(record["schema"]) is not int or record["schema"] != 2:
        errors.append("schema: migrate the record to version 2")
    for key in ("invocation", "scope", "candidate"):
        if not text(record[key]):
            errors.append(f"{key}: nonempty bounded text required")
    if not isinstance(record["law_sha"], str) or not re.fullmatch(r"[0-9a-f]{40}", record["law_sha"]):
        errors.append("law_sha: full frozen commit required")
    if record["claim"] not in ("complete", "partial", "stopped"):
        errors.append("claim: complete, partial or stopped required")
    closing = require_complete or record["claim"] == "complete"
    if require_complete and record["claim"] != "complete":
        errors.append("completion requested but record does not claim complete")

    mode = record["publication_mode"]
    if mode not in ("git", "git-and-destination", "destination", "suspended", "conversation"):
        errors.append("explicit publication disposition required")
    git_required = mode in ("git", "git-and-destination")

    evidence = {}
    for item in rows(record["evidence"], "evidence"):
        if not fields(item, "id kind subject reference", "evidence item"):
            continue
        identity = item["id"]
        if not text(identity) or identity in evidence:
            errors.append("evidence: nonempty unique ID required")
            continue
        if not isinstance(item["kind"], str) or item["kind"] not in KINDS:
            errors.append(f"{identity}: unknown evidence class")
        if not text(item["subject"]) or not text(item["reference"]):
            errors.append(f"{identity}: subject and reference required")
        evidence[identity] = item

    def references(value, label, needed=False):
        refs = rows(value, label)
        valid = []
        seen = set()
        for identity in refs:
            if not isinstance(identity, str) or identity not in evidence or identity in seen:
                errors.append(f"{label}: unknown, invalid or duplicate evidence reference")
                continue
            seen.add(identity)
            valid.append(evidence[identity])
        if needed and not valid:
            errors.append(f"{label}: evidence required")
        return valid

    stages = rows(record["stages"], "stages")
    stage_ids = []
    for item in stages:
        if not fields(item, "stage status reason evidence", "stage"):
            continue
        number, status = item["stage"], item["status"]
        if type(number) is not int:
            errors.append("stage: integer required")
        stage_ids.append(number)
        if status not in ("done", "open", "na"):
            errors.append("stage: unknown status")
        refs = references(item["evidence"], f"stage {number}", status == "done")
        if not text(item["reason"]):
            errors.append(f"stage {number}: exit result or reason required")
        if status == "na" and number not in (3, 9):
            errors.append(f"stage {number}: cannot be N/A")
        if closing and status == "open":
            errors.append(f"stage {number}: open at completion")
        if number in (5, 6, 7, 8, 10) and status == "done" and not any(
                r["subject"] == record["candidate"] for r in refs):
            errors.append(f"stage {number}: current candidate evidence required")
        if number == 9 and status == "na":
            if mode not in ("suspended", "conversation"):
                errors.append("stage 9: publication required by disposition")
            kind = "authorization" if mode == "suspended" else "analysis"
            if not any(r["kind"] == kind and r["subject"] == record["scope"] for r in refs):
                errors.append("stage 9: cite the explicit scope exception or conversational classification")
        if number == 9 and status == "done" and mode in ("suspended", "conversation"):
            errors.append("stage 9: disposition conflicts with publication")
        if number == 9 and status == "done":
            kinds = {r["kind"] for r in refs if isinstance(r["kind"], str)
                     and r["subject"] == record["candidate"]}
            if "authorization" not in kinds or "publication" not in kinds:
                errors.append("stage 9: authorization and observed destination evidence required")
            if mode in ("destination", "git-and-destination") and not kinds.intersection(
                    {"runtime", "install", "physical", "package"}):
                errors.append("stage 9: destination-specific evidence required")
            if not git_required:
                if "publication" in record:
                    errors.append("Git handoff conflicts with disposition")
                continue
            handoff = record.get("publication")
            if not isinstance(handoff, dict):
                errors.append("stage 9: commit-pinned publication record required")
            else:
                base = handoff.get("initial_sha")
                final = handoff.get("remote_sha")
                sha = handoff.get("commit_sha")
                if not all(isinstance(v, str) and re.fullmatch(r"[0-9a-f]{40}", v)
                           for v in (base, final, sha)) or final != sha:
                    errors.append("stage 9: full initial and matching observed remote commit required")
                url = handoff.get("commit_url")
                if not isinstance(url, str) or not re.fullmatch(
                        r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/commit/" + re.escape(str(sha)), url):
                    errors.append("stage 9: canonical commit URL required")
                if handoff.get("branch") not in ("main", "staging"):
                    errors.append("stage 9: unauthorized branch")
                if not any(r["kind"] == "publication" and r["subject"] == record["candidate"]
                           and r["reference"] == url for r in refs):
                    errors.append("stage 9: observed publication must reference this commit")
                paths = handoff.get("changed_files")
                if not isinstance(paths, list) or not paths or not all(text(path) for path in paths) or len(set(paths)) != len(paths):
                    errors.append("stage 9: changed-file inventory required")
                if closing and (type(handoff.get("open_pull_requests")) is not int
                                or handoff["open_pull_requests"] != 0):
                    errors.append("closeout: verified zero open pull requests required")
    if stage_ids != list(range(1, 11)):
        errors.append("all ten stages must appear exactly once in order")

    if "publication" in record and not any(
            isinstance(stage, dict) and stage.get("stage") == 9 and stage.get("status") == "done"
            for stage in rows(record["stages"], "stages")):
        errors.append("publication evidence requires completed stage 9")
    if closing and isinstance(record["evolution"], dict) and record["evolution"].get("status") == "in-pr":
        errors.append("closeout: integration PR still open")

    criteria = rows(record["acceptance"], "acceptance")
    if not criteria:
        errors.append("at least one acceptance criterion required")
    seen_criteria = set()
    for item in criteria:
        if not fields(item, "id criterion status required_evidence evidence", "criterion"):
            continue
        identity = item["id"]
        if not text(identity) or identity in seen_criteria:
            errors.append("criterion: unique nonempty ID required")
            continue
        seen_criteria.add(identity)
        if not text(item["criterion"]) or item["status"] not in ("pass", "fail", "open"):
            errors.append(f"{identity}: criterion and valid status required")
        needed = rows(item["required_evidence"], f"{identity} required_evidence")
        if (not needed or any(not isinstance(k, str) or k not in KINDS for k in needed)
                or len(set(k for k in needed if isinstance(k, str))) != len(needed)):
            errors.append(f"{identity}: unique known evidence classes required")
        refs = references(item["evidence"], identity, item["status"] == "pass")
        if item["status"] == "pass":
            current = {r["kind"] for r in refs if r["subject"] == record["candidate"] and isinstance(r["kind"], str)}
            if any(not isinstance(kind, str) or kind not in current for kind in needed):
                errors.append(f"{identity}: required evidence on the current candidate missing")
        if closing and item["status"] != "pass":
            errors.append(f"{identity}: unmet acceptance at completion")

    gate_ids = []
    for item in rows(record["section0"], "section0"):
        if not fields(item, "item status reason evidence", "Section 0 item"):
            continue
        number, status = item["item"], item["status"]
        if type(number) is not int:
            errors.append("Section 0: integer item required")
        gate_ids.append(number)
        if status not in ("pass", "fail", "na", "open") or not text(item["reason"]):
            errors.append(f"Section 0 {number}: status and reason required")
        refs = references(item["evidence"], f"Section 0 {number}", status == "pass")
        if status == "pass" and not any(r["subject"] == record["candidate"] for r in refs):
            errors.append(f"Section 0 {number}: current candidate evidence required")
        if closing and status in ("fail", "open"):
            errors.append(f"Section 0 {number}: incomplete at completion")
    if gate_ids != list(range(1, 16)):
        errors.append("all 15 Section 0 items must appear exactly once in order")

    evolution = record["evolution"]
    if fields(evolution, "status evidence", "evolution"):
        if evolution["status"] not in ("unstarted", "staged", "in-pr", "accepted"):
            errors.append("evolution: unknown status")
        references(evolution["evidence"], "evolution", evolution["status"] != "unstarted")
        if closing and evolution["status"] == "unstarted":
            errors.append("evolution: missing at completion")
    audit = rows(record["self_audit"], "self_audit")
    if any(not text(line) for line in audit) or (closing and not 3 <= len(audit) <= 12):
        errors.append("self_audit: completion requires 3-12 nonempty lines")
    if any(not text(line) for line in rows(record["remaining"], "remaining")):
        errors.append("remaining: nonempty next-action descriptions required")
    return errors


def verify_remote(handoff, repository, initial_sha):
    """Observe the scoped branch and its full Git path delta without updating caller refs."""
    if not isinstance(repository, str) or not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+", repository):
        raise ValueError("authorized repository required")
    if initial_sha != handoff["initial_sha"]:
        raise ValueError("authorized initial SHA differs")
    url = f"https://github.com/{repository}"
    sha, branch = handoff["commit_sha"], handoff["branch"]
    if handoff["commit_url"] != f"{url}/commit/{sha}":
        raise ValueError("commit URL outside authorized repository")
    with tempfile.TemporaryDirectory() as folder:
        def git(*args):
            return subprocess.check_output(["git", "-C", folder, *args], timeout=120)
        git("init", "--bare", "--quiet")
        git("fetch", "--quiet", "--no-tags", url, f"refs/heads/{branch}")
        if git("rev-parse", "FETCH_HEAD").decode().strip() != sha:
            raise ValueError("remote branch tip differs")
        git("merge-base", "--is-ancestor", initial_sha, sha)
        raw = git("diff", "--no-renames", "--name-only", "-z", initial_sha, sha)
        paths = raw.decode("utf-8", errors="surrogateescape").split("\0")[:-1]
        if sorted(paths) != sorted(handoff["changed_files"]):
            raise ValueError("remote changed-file inventory differs")
        endpoint = f"repos/{repository}/pulls?state=open&per_page=1"
        try:
            response = subprocess.check_output(["gh", "api", endpoint], timeout=30,
                                               stderr=subprocess.DEVNULL)
        except (FileNotFoundError, subprocess.CalledProcessError):
            with urlopen("https://api.github.com/" + endpoint, timeout=30) as stream:
                response = stream.read(MAX_BYTES + 1)
        if len(response) > MAX_BYTES or json.loads(response) != []:
            raise ValueError("zero open PRs could not be verified")
        tip = git("ls-remote", "--exit-code", url, f"refs/heads/{branch}").split()
        if tip != [sha.encode(), f"refs/heads/{branch}".encode()]:
            raise ValueError("branch moved during verification")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--require-complete", action="store_true")
    parser.add_argument("--repository", help="Director-authorized GitHub owner/repository")
    parser.add_argument("--initial-sha", help="independently frozen task baseline")
    args = parser.parse_args(argv)
    try:
        with args.record.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("record exceeds size bound")
        record = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_object)
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        print(f"UNREADABLE: workflow record ({type(exc).__name__})")
        return 2
    errors = check(record, args.require_complete)
    if errors:
        for error in errors:
            print(f"INVALID RECORD: {error}")
        return 1
    if record.get("publication") and (record["claim"] == "complete" or args.require_complete):
        try:
            verify_remote(record["publication"], args.repository, args.initial_sha)
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            print(f"UNVERIFIED: remote publication ({exc})")
            return 1
    print(f"VALID RECORD ({record['claim']}): independently inspect cited evidence; "
          "this is not proof of execution, authorization or compliance")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
