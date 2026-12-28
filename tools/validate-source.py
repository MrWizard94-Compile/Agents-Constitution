#!/usr/bin/env python3
"""Validate the canonical WPAI Constitution source without network access."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "MrWizard94-Compile/Agents-Constitution"
VERSION_RE = re.compile(r"\d+\.\d+\.\d+\Z")
HEADING_ID_RE = re.compile(r"^#{2,3} ([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+-\d{3})\b", re.MULTILINE)
LINK_RE = re.compile(r"(?<!!)\[[^]]+\]\(([^)]+)\)")
PROTECTED = {
    "CONST-AUTH-001", "CONST-QUALITY-001", "CONST-COMPLETE-001", "CONST-DEP-001",
    "CONST-DONE-001", "CONST-GATE-001", "CONST-CRAFT-001",
    "CONST-RESOURCEFUL-001", "ENG-WARN-001",
    "TEST-BEHAVIOR-001", "DOC-SYNC-001", "SEC-INPUT-001",
    "GOV-SSOT-001", "GOV-EVOLVE-001",
}
MINIMUM_MIRROR = {
    "SKILL.md", "AGENTS.md", "SOP.md", "VERSION", "SOURCE.json",
    "references/always-load.md", "docs/QUALITY-ASSURANCE-MAP.md",
    "references/workflow-record.md", "templates/WORKFLOW-RECORD.json",
    "tools/check-workflow-record.py",
    "governance/EVOLUTION.md",
    "governance/RULE-REGISTRY.md", "law/ENGINEERING.md", "law/SECURITY.md",
    "law/OPERATIONS.md", "law/COLLABORATION.md", "law/SPECIALIST.md",
}


def local_links(path: Path, root: Path, body: str) -> list[str]:
    errors: list[str] = []
    for raw in LINK_RE.findall(body):
        target = raw.split("#", 1)[0].strip("<>")
        if not target or re.match(r"[a-z]+://", target) or target.startswith("mailto:"):
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.is_relative_to(root.resolve()) or not resolved.exists():
            errors.append(f"broken local link in {path.relative_to(root)}: {raw}")
    return errors


def craft_contract_errors(agents: str) -> list[str]:
    """Guard the operational anti-slop rule, not just its registry entry."""
    section = re.search(
        r"^### CONST-CRAFT-001\b.*?\n(.*?)(?=^## |\Z)",
        agents,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["CONST-CRAFT-001 detailed rule missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = ("ai slop", "generic filler", "real intended use", "independent oracle", "human-accepted")
    return [f"CONST-CRAFT-001 missing operational safeguard: {term}" for term in required if term not in normalized]


def resourcefulness_contract_errors(agents: str, skill: str, sop: str) -> list[str]:
    """Guard core prominence and operational clauses, not agent competence."""
    section = re.search(
        r"^### CONST-RESOURCEFUL-001\b[^\n]*\n(.*?)(?=^#{2,3} |\Z)",
        agents,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["CONST-RESOURCEFUL-001 detailed rule missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "technical roadblocks are not hard blocks. build a workaround.",
        "highest-priority engineering", "implement a viable workaround",
        "materially different approaches", "original acceptance criteria",
        "must not weaken", "unproductive retry loop", "before declaring work blocked",
        "continue independent work", "does not grant new authority", "essential input",
    )
    errors = [f"CONST-RESOURCEFUL-001 missing operational safeguard: {term}"
              for term in required if term not in normalized]
    protected = re.search(r"^## Protected rules\n(.*?)(?=^#{2,3} |\Z)", agents,
                          re.MULTILINE | re.DOTALL)
    if protected is None or not re.search(r"^\| `CONST-RESOURCEFUL-001` \|", protected.group(1), re.MULTILINE):
        errors.append("CONST-RESOURCEFUL-001 missing protected-core entry")
    for path, body in (("SKILL.md", skill), ("SOP.md", sop)):
        if "CONST-RESOURCEFUL-001" not in body:
            errors.append(f"{path} must route technical roadblocks to CONST-RESOURCEFUL-001")
    return errors


def completeness_contract_errors(agents: str, skill: str, sop: str) -> list[str]:
    """Guard enumerated named controls as independent acceptance units."""
    section = re.search(
        r"^### CONST-COMPLETE-001\b[^\n]*\n(.*?)(?=^#{2,3} |\Z)",
        agents,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["CONST-COMPLETE-001 detailed rule missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "complete, wired, dependency-closed",
        "no placeholders or production todos",
        "each named item is an independent acceptance unit",
        "enumerates named player-facing controls, fields, or surfaces",
        "recorded as an unmet acceptance item",
        "fails `const-complete-001`, `const-done-001`, and section 0 item 1",
    )
    errors = [f"CONST-COMPLETE-001 missing operational safeguard: {term}"
              for term in required if term not in normalized]
    protected = re.search(r"^## Protected rules\n(.*?)(?=^#{2,3} |\Z)", agents,
                          re.MULTILINE | re.DOTALL)
    if protected is None or not re.search(r"^\| `CONST-COMPLETE-001` \|", protected.group(1), re.MULTILINE):
        errors.append("CONST-COMPLETE-001 missing protected-core entry")
    done = re.search(r"^## Definition of Done\n(.*?)(?=^## |\Z)", agents, re.MULTILINE | re.DOTALL)
    if done is None or "CONST-COMPLETE-001" not in done.group(1):
        errors.append("Definition of Done must apply CONST-COMPLETE-001")
    gate = re.search(r"^## 0\. Mandatory pre-delivery gate\n(.*?)(?=^## |\Z)", agents,
                     re.MULTILINE | re.DOTALL)
    if gate is None or "CONST-COMPLETE-001" not in gate.group(1):
        errors.append("Section 0 item 1 must apply CONST-COMPLETE-001")
    for path, body in (("SKILL.md", skill), ("SOP.md", sop)):
        if "CONST-COMPLETE-001" not in body:
            errors.append(f"{path} must route enumerated named controls to CONST-COMPLETE-001")
    return errors


def quality_contract_errors(agents: str, skill: str, sop: str) -> list[str]:
    """Guard quality-before-speed, its rank, and the Done/gate failure wire."""
    section = re.search(
        r"^### CONST-QUALITY-001\b[^\n]*\n(.*?)(?=^#{2,3} |\Z)",
        agents,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["CONST-QUALITY-001 detailed rule missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "correctness and completeness always outrank speed of output, with no exceptions",
        "take the time to understand, plan, verify, and do it right the first time",
        "never trade quality for faster output, a shorter turnaround, or the appearance of progress",
        "never ship a rushed partial to look responsive",
        "cost-token-001",
        "token efficiency comes from avoiding rework and churn, never from cutting verification",
        "urgency from anyone except the human director never justifies skipping checks",
        "director-set deadline must be disclosed as a quality trade-off, not hidden",
        "skipped applicable verification for speed fails",
        "passing a check by weakening, bypassing or redefining it",
        "narrowing the task so its hard part drops out, counts as skipping that check",
    )
    errors = [f"CONST-QUALITY-001 missing operational safeguard: {term}"
              for term in required if term not in normalized]
    protected = re.search(r"^## Protected rules\n(.*?)(?=^#{2,3} |\Z)", agents,
                          re.MULTILINE | re.DOTALL)
    rows = re.findall(r"^\| `([^`]+)` \|", protected.group(1), re.MULTILINE) if protected else []
    if protected is None or "CONST-QUALITY-001" not in rows:
        errors.append("CONST-QUALITY-001 missing protected-core entry")
    elif len(rows) < 2 or rows[0] != "CONST-AUTH-001" or rows[1] != "CONST-QUALITY-001":
        errors.append("CONST-QUALITY-001 must rank immediately after CONST-AUTH-001")
    done = re.search(r"^## Definition of Done\n(.*?)(?=^## |\Z)", agents, re.MULTILINE | re.DOTALL)
    if done is None or "CONST-QUALITY-001" not in done.group(1):
        errors.append("Definition of Done must apply CONST-QUALITY-001")
    gate = re.search(r"^## 0\. Mandatory pre-delivery gate\n(.*?)(?=^## |\Z)", agents,
                     re.MULTILINE | re.DOTALL)
    item = ""
    if gate:
        match = re.search(r"^\| 1 \|.*$", gate.group(1), re.MULTILINE)
        if match:
            item = " ".join(match.group(0).casefold().split())
    if "const-quality-001" not in item or "skipped applicable verification for speed" not in item:
        errors.append("Section 0 item 1 must fail a delivery that skipped applicable verification for speed")
    for path, body in (("SKILL.md", skill), ("SOP.md", sop)):
        if "CONST-QUALITY-001" not in body:
            errors.append(f"{path} must route speed pressure to CONST-QUALITY-001")
    return errors


def cache_link_contract_errors(specialist: str) -> list[str]:
    """Guard the transform-cache linkage rule, not just its registry entry."""
    section = re.search(
        r"^### LOW-CACHE-001\b.*?\n(.*?)(?=^### |\Z)",
        specialist,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["LOW-CACHE-001 detailed rule missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = ("side effect", "cached caller", "defined before")
    return [f"LOW-CACHE-001 missing linkage safeguard: {term}" for term in required if term not in normalized]


def integrated_resource_contract_errors(engineering: str) -> list[str]:
    """Guard system-level acceptance when a provider runs inside a larger host."""
    section = re.search(
        r"^### PERF-BUDGET-001\b.*?\n(.*?)(?=^### |\Z)",
        engineering,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["PERF-BUDGET-001 detailed rule missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "corpus size", "file-type scope", "cold startup", "usable host",
        "peak aggregate", "fast backend", "restore an ineffective trial",
    )
    return [f"PERF-BUDGET-001 missing integrated resource safeguard: {term}"
            for term in required if term not in normalized]


def agent_telemetry_boundary_errors(engineering: str) -> list[str]:
    """Guard whole-task provider-telemetry and partition-inclusion boundaries in PERF-BUDGET-001."""
    section = re.search(
        r"^### PERF-BUDGET-001\b[^\n]*\n(.*?)(?=^#{2,3} |\Z)",
        engineering,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["PERF-BUDGET-001 detailed rule missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "exact provider-telemetry boundary for the whole agent task",
        "caller-facing tool-call counts",
        "serialized wire bytes",
        "active context-window occupancy snapshots",
        "shared rolling quota windows",
        "client list-price estimates",
        "exact-version partition inclusion rules",
        "keep the live token-efficiency claim open",
    )
    return [
        f"PERF-BUDGET-001 missing agent-telemetry boundary safeguard: {term}"
        for term in required
        if term not in normalized
    ]


def unread_input_contract_errors(collaboration: str) -> list[str]:
    """Guard the unread-input clause, not just the CTX-ASSUME-001 heading."""
    section = re.search(
        r"^### CTX-ASSUME-001\b.*?\n(.*?)(?=^### |\Z)",
        collaboration,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["CTX-ASSUME-001 detailed rule missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "page shell", "**unread** or **partial**", "do not bypass access controls",
        "do not reconstruct", "acceptance criterion", "carry the gap into the handoff",
    )
    return [f"CTX-ASSUME-001 missing unread-input safeguard: {term}" for term in required if term not in normalized]


def subprocess_env_contract_errors(security: str) -> list[str]:
    """Guard per-executable subprocess environment allow-list isolation in SEC-PRIV-001."""
    section = re.search(
        r"^### SEC-PRIV-001\b[^\n]*\n(.*?)(?=^#{2,3} |\Z)",
        security,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["SEC-PRIV-001 detailed rule missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "explicit per-executable allow-list profiles",
        "rather than copying the parent environment with a denylist",
        "ambient host or sibling-tool secrets are excluded by default",
        "withheld from sibling profiles that do not need them",
    )
    return [
        f"SEC-PRIV-001 missing subprocess-env safeguard: {term}"
        for term in required
        if term not in normalized
    ]


def freeze_contract_errors(evolution: str, skill: str) -> list[str]:
    """Guard the frozen-load integrity contract, not just the freeze heading."""
    section = re.search(
        r"^## GOV-FREEZE-001\b.*?\n(.*?)(?=^## |\Z)",
        evolution,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["GOV-FREEZE-001 section missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = ("byte-exact", "summariz", "orientation", "skill-version", "check-frozen-load")
    errors = [f"GOV-FREEZE-001 missing load-integrity safeguard: {term}" for term in required if term not in normalized]
    if "check-frozen-load" not in skill.casefold():
        errors.append("SKILL.md must point to tools/check-frozen-load.py")
    return errors


def review_slot_closeout_errors(evolution: str) -> list[str]:
    """Guard in-invocation merge and retirement of eligible green review-slot PRs."""
    section = re.search(
        r"^## GOV-CHANGE-001\b.*?\n(.*?)(?=^## |\Z)",
        evolution,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["GOV-CHANGE-001 section missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "do not leave an eligible green review-slot pr open",
        "blocks `staging`",
        "confirm `staging` retirement",
    )
    return [
        f"GOV-CHANGE-001 missing review-slot closeout safeguard: {term}"
        for term in required
        if term not in normalized
    ]


def reviewed_evidence_contract_errors(root: Path) -> list[str]:
    """Preserve reviewed operational clauses in their own canonical sections.

    These are structural guards, not proof of future agent compliance.
    """
    requirements = {
        ("law/ENGINEERING.md", "ENG-REPRO-001"): (
            "platform-independent digest over a documented canonical serialization",
            "hasher whose key changes per process",
            "fused multiply-add contraction as known nondeterminism",
            "must document how to update the pins after a reviewed change",
            "do not refresh goldens only to make a divergent platform pass",
            "separate canonical decoded-payload verification from committed container-file integrity",
            "documented decoded payload representation",
            "rather than compressor- or encoder-dependent container bytes",
            "do not silently drop container tamper checks",
        ),
        ("law/ENGINEERING.md", "DOC-SYNC-001"): (
            "historical evidence or current contract",
            "not on the project's accepted branch",
            "records conflicts between those changes",
            "do not silently prefer one change",
            "exact output label for each number",
            "must not replace it",
        ),
        ("law/ENGINEERING.md", "TEST-REGRESSION-001"): (
            "a change must not pass a check by defeating it",
            "unless the same change carries a gate-change record",
            "make a ci step fail open",
            "bypass hooks with",
            "remove lines from the checker, workflow or configuration that gates that same change",
            "the record is disclosure, not a pass",
            "leaves the check intact, reports the gate open with the exact failing command and output",
            "relabel the remaining work as deferred or out of scope",
            "accept its own trade-off against an acceptance target",
            "an item a reviewer finds only partly fixed is not done",
            "from the live constant or from a round trip through the production writer",
            "keeps that old literal",
            "prove each axis with its own fixture",
            "a fixture that changes two axes at once does not prove",
        ),
        ("law/ENGINEERING.md", "TEST-DOMAIN-001"): (
            "both ordered declarations",
            "equal size with swapped fields is a failure",
            "states whether gpu pipeline validation actually ran",
            "is an open acceptance gate, not a pass",
            "at the production timestep",
            "does not satisfy a claim about the composed production tick",
            "at a refresh rate above the tick rate, at the tick rate, and with a hitch",
            "zero-tick frame",
            "large on more than one axis at once",
            "not at one hand-picked point",
            "the threshold must fall inside that distribution",
            "passes only because of the band clause",
            "the clause is dead and its test is not evidence for it",
            "cross-platform determinism claim uses the golden-hash controls",
        ),
        ("law/SECURITY.md", "SEC-SUPPLY-001"): (
            "resolves to the commit of that tag or release",
            "a pin that does not exist, or that resolves to a different commit, is a supply-chain defect",
        ),
        ("law/OPERATIONS.md", "VCS-HISTORY-001"): (
            "when the director has authorized rewriting a dependent branch",
            "pre-squash commits are not replayed",
            "keep the squash result",
            "confirm the cutoff is an ancestor of the branch being moved",
            "do not fetch an unrelated cutoff and drop commits",
        ),
        ("law/ENGINEERING.md", "ENG-STACK-001"): (
            "project-owned compile tasks", "configured task graph",
            "source ownership does not waive a relevant warning", "identical source and compiler inputs"),
        ("law/ENGINEERING.md", "ENG-FW-001"): (
            "actual resolver order", "earlier layer", "initial load and explicit reload",
            "positive repair marker", "preserving unrelated diagnostics"),
        ("law/ENGINEERING.md", "TEST-OBSERVE-001"): (
            "cause is identified", "fails if that cause returns",
            "later successful repetition of the same check does not close",
            "another machine, operating system, or ci runner does not close",
            "a pass of a different entry point, process, or backend does not close an observation about another",
            "a later command in the same step does not close an earlier non-zero exit",
            "raising a timeout, dropping the assertion, or retrying until green is not identification",
        ),
        ("law/ENGINEERING.md", "TEST-PARITY-001"): (
            "pinned commit sha",
            "fail closed if the reference checkout or comparator is missing or skipped",
            "silently skipped parity suites is not proof",
            "live fixture and negative-control comparison",
            "pinned historical git object",
            "shallow checkout",
            "bounded fetch into a disposable repository",
            "a full-history checkout performs no fetch",
            "message naming the missing sha",
            "do not report a missing commit as a missing path",
        ),
        ("law/ENGINEERING.md", "TEST-QUALITY-001"): (
            "is not rebuilt inside the test from the code or constants under test",
            "round-tripping through the same encoder and decoder pair",
            "not a mock or stub of the unit the test claims to verify",
            "production code must not detect a test, fixture or ci environment",
            "removing that wiring must fail a test",
            "named quantity through the shipped production type or path", "contract's units",
            "payload bytes from index nodes", "absent-or-zero payload buffer",
            "round-trips the declared cell count", "shipped store", "world-space metres",
            "full authored tile", "without sliding", "every mesh producer",
            "independent outward-winding oracle", "back-face culled", "substitute mesh"),
        ("law/OPERATIONS.md", "VCS-INTEG-001"): (
            "a ci workflow is not a merge barrier until the hosting branch rules require its checks",
            "names the exact required check names",
            "name the old and new check names",
            "caps workflow token permissions",
            "names and links its prerequisite",
            "merges only after that prerequisite",
            "move every per-iteration action from the old loop into that function",
            "a frame that drains zero ticks",
            "hosting provider", "ahead/behind", "merge commit", "do not rebase",
            "without publishing", "only in combination", "separately authorized"),
        ("law/OPERATIONS.md", "MIG-VERIFY-001"): (
            "each named acceptance action is its own evidence unit",
            "evidence of that action and its observable result",
            "another path does not satisfy the action", "do not close a migration gate on the sibling token"),
        ("law/OPERATIONS.md", "MIG-CLEAN-001"): (
            "verify commit reachability and repository visibility against the live hosting api",
            "inventory gitignored non-reproducible user data, credentials, and sibling or detached worktrees",
            "keep secrets off-remote in a private local vault",
            "checksum-verify oversized non-reproducible assets",
            "confirm exact remote shas and archive digests prior to deletion"),
        ("law/OPERATIONS.md", "OPS-DEL-002"): (
            "a displayed excerpt is not a complete replacement file", "complete workspace file",
            "including definitions and tests outside the edited region", "intentionally authorized deletion"),
        ("law/OPERATIONS.md", "REL-HARDEN-001"): (
            "non-publishing dry run before the change that adds it merges",
            "the published remote object exists",
            "independently downloaded copy matches the built artifact",
            "a pre-upload checksum is not that proof",
            "approver, the time and the source", "do not invent a trial",
            "do not treat the approval record as that observation",
            "do not treat an observed trial, demo or live-consumer result as the human approval"),
        ("law/OPERATIONS.md", "REL-DETERM-001"): (
            "raw lossless byte sequences",
            "unambiguous length-prefixed framing",
            "lossy normalization before hashing",
            "newline, cr/lf, binary-byte, and delimiter-collision negative controls"),
        ("law/COLLABORATION.md", "AI-COORD-002"): (
            "explicit default for each absent field",
            "test a document written before the field existed",
            "unknown fields stay rejected and the original bytes stay untouched",
            "do not push to that shared branch",
            "freeze it in one reviewed note before either side changes it",
            "names the stable bytes, the migration for old data, and who may change it",
            "intentionally inherited uncommitted changes", "each worker's delta",
            "do not overwrite newer parent changes"),
        ("law/COLLABORATION.md", "AI-COORD-003"): (
            "terminal outcome and collected result", "immutable integrated candidate",
            "failed or interrupted turn", "does not prove completed implementation or review"),
        ("law/SPECIALIST.md", "LOW-RISK-001"): (
            "owner of each discontinuity", "boundary inside one callback", "inactive consumer joining later",
            "independently constructed sequence", "measure callback cost under the transition workload"),
    }
    errors = []
    for (relative, rule), phrases in requirements.items():
        body = (root / relative).read_text(encoding="utf-8-sig")
        section = re.search(rf"^### {re.escape(rule)}\b[^\n]*\n(.*?)(?=^#{{2,3}} |\Z)",
                            body, re.MULTILINE | re.DOTALL)
        if section is None:
            errors.append(f"{rule} reviewed evidence home missing")
            continue
        normalized = " ".join(section.group(1).casefold().split())
        errors.extend(f"{rule} reviewed safeguard missing: {phrase}"
                      for phrase in phrases if phrase not in normalized)
    sop = " ".join((root / "SOP.md").read_text(encoding="utf-8-sig").casefold().split())
    for rule in ("mig-verify-001", "test-quality-001", "test-observe-001", "rel-harden-001", "vcs-integ-001"):
        if rule not in sop:
            errors.append(f"SOP.md missing reviewed evidence route: {rule.upper()}")
    return errors


def workflow_contract_errors(root: Path) -> list[str]:
    """Guard workflow structure and routes; cannot prove task execution."""
    errors: list[str] = []
    sop = (root / "SOP.md").read_text(encoding="utf-8-sig")
    contract = re.search(r"^## SOP-EXEC-001\b[^\n]*\n(.*?)(?=^## |\Z)", sop, re.M | re.S)
    if contract is None:
        errors.append("SOP-EXEC-001 execution contract missing")
    else:
        body = " ".join(contract.group(1).casefold().split())
        for term in ("every invocation", "must use this sop", "all ten stages",
                     "reading or mentioning the sop is not execution", "run record",
                     "reopen every affected", "existing invocation and freeze",
                     "account for stages 9 and 10", "stop, pause or cancellation"):
            if term not in body:
                errors.append(f"SOP-EXEC-001 missing safeguard: {term}")
    stages = list(re.finditer(r"^## (\d+)\. [^\n]+\n(.*?)(?=^## |\Z)", sop, re.M | re.S))
    if [int(match.group(1)) for match in stages] != list(range(1, 11)):
        errors.append("SOP must define ten ordered stages exactly once")
    safeguards = {
        1: ("acceptance criteria", "required evidence class"),
        2: ("before editing", "recovery paths"),
        3: ("primary standards", "trust boundaries"),
        4: ("full requested outcome", "rollback"),
        5: ("preserve behavior", "const-resourceful-001"),
        6: ("independent oracle", "tests, fixtures, mocks, skips, and ci gates"),
        7: ("exact commands", "withdraw unsupported claims"),
        8: ("15-point section 0", "sop run record"),
        9: ("director authorized", "verify remote state", "before retry", "observation window"),
        10: ("staged, not propagated", "do not leave an eligible green pr open", "final candidate", "re-score section 0"),
    }
    for match in stages:
        number = int(match.group(1))
        body = " ".join(match.group(2).casefold().split())
        for term in safeguards.get(number, ()):
            if term not in body:
                errors.append(f"SOP stage {number} missing safeguard: {term}")
    for relative in ("SKILL.md", "AGENTS.md", "references/always-load.md"):
        body = (root / relative).read_text(encoding="utf-8-sig")
        if "SOP-EXEC-001" not in body:
            errors.append(f"{relative} must route to SOP-EXEC-001")
    return errors




def mirror_verify_contract_errors(evolution: str) -> list[str]:
    """Guard read-only canonical-equivalence mirror verification in GOV-MIRROR-001."""
    section = re.search(
        r"^## GOV-MIRROR-001\b.*?\n(.*?)(?=^## |\Z)",
        evolution,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return ["GOV-MIRROR-001 section missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "manifest self-consistency alone does not prove canonical equivalence",
        "distribution/sync.py --verify-only --ref",
        "no unfinished installer journals",
    )
    return [
        f"GOV-MIRROR-001 missing canonical-equivalence safeguard: {term}"
        for term in required
        if term not in normalized
    ]


def director_delegation_errors(evolution: str, sop: str) -> list[str]:
    """Guard the bounded standing Director delegation in GOV-CHANGE-001 and its SOP Stage 9 pointer."""
    section = re.search(r"^## GOV-CHANGE-001\b.*?\n(.*?)(?=^## |\Z)", evolution, re.MULTILINE | re.DOTALL)
    if section is None:
        return ["GOV-CHANGE-001 section missing"]
    normalized = " ".join(section.group(1).casefold().split())
    required = (
        "standing director delegation",
        "the approval came from the human director; keeper did not grant it to itself",
        "a change that weakens nothing",
        "still needs the director's explicit yes in conversation before merge",
        "step 6 above is unchanged",
        "does not approve spending, destructive actions",
        "recheck trigger",
    )
    errors = [f"GOV-CHANGE-001 delegation safeguard missing: {term}" for term in required if term not in normalized]
    stage = re.search(r"^## 9\. [^\n]+\n(.*?)(?=^## |\Z)", sop, re.MULTILINE | re.DOTALL)
    body = " ".join(stage.group(1).casefold().split()) if stage else ""
    for term in ("standing director delegation recorded under gov-change-001",
                 "every other item in this list still needs its own approval"):
        if term not in body.replace('`', ""):
            errors.append(f"SOP stage 9 delegation pointer missing: {term}")
    return errors


def document_version_errors(documents: dict[str, str], version: str) -> list[str]:
    """Each governed document header states the single pack VERSION (Versioning)."""
    errors = []
    for name, body in documents.items():
        found = re.findall(r"^\*\*Version:\*\* (\S+)$", body, re.MULTILINE)
        if found != [version]:
            errors.append(f"{name} Version header {found} does not equal VERSION {version}")
    return errors


def readme_tool_errors(readme: str, tools: list[str]) -> list[str]:
    """DOC-SYNC-001: README documents every shipped tool and its audit modes."""
    errors = [f"README.md does not document tools/{name}" for name in tools if name not in readme]
    for flag in ("--from-git", "--verify-only", "--closeout"):
        if flag not in readme:
            errors.append(f"README.md does not document {flag}")
    return errors


def candidate_id_registry_errors(manifest: str, registry: str) -> list[str]:
    """Every rule-shaped ID named in the proposal register is in the registry (active, retired or never adopted)."""
    ids = sorted(set(re.findall(r"\b[A-Z]{2,7}(?:-[A-Z]{2,12})?-\d{3}\b", manifest)))
    return [f"proposal register names unregistered ID: {rule}" for rule in ids if rule not in registry]


def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    required = MINIMUM_MIRROR | {"README.md", "CHANGELOG.md", "evolution/LEDGER.md", "docs/ARCHITECTURE.md", "docs/SOURCE-INVENTORY.md"}
    for rel in sorted(required):
        if not (root / rel).is_file():
            errors.append(f"missing required file: {rel}")
    if errors:
        return errors

    version = (root / "VERSION").read_text(encoding="utf-8-sig").strip()
    if not VERSION_RE.fullmatch(version):
        errors.append(f"invalid VERSION: {version!r}")
    try:
        source = json.loads((root / "SOURCE.json").read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as exc:
        return errors + [f"invalid SOURCE.json: {exc}"]
    if source.get("schema") != 2 or source.get("name") != "wpai-constitution":
        errors.append("SOURCE.json must identify schema-2 wpai-constitution")
    if source.get("canonical_repository") != REPO or source.get("canonical_url") != f"https://github.com/{REPO}":
        errors.append("SOURCE.json canonical identity mismatch")
    if source.get("skill_version") != version:
        errors.append("SOURCE.json version mismatch")
    for field, expected in (("local_install_is_authoritative", False), ("freeze_revision_per_invocation", True), ("mandatory_meaningful_evolution_per_invocation", True)):
        if source.get(field) is not expected:
            errors.append(f"SOURCE.json {field} mismatch")
    mirrors = source.get("default_mirror_paths", [])
    if (
        not isinstance(mirrors, list)
        or not any(".codex/skills/wpai-constitution" in str(p) for p in mirrors)
        or not any(".grok/skills/wpai-constitution" in str(p) for p in mirrors)
        or not any(".gemini/config/skills/wpai-constitution" in str(p) for p in mirrors)
    ):
        errors.append("default Codex, Grok, and Antigravity WPAI mirrors required")
    files = source.get("mirror_files", [])
    if not isinstance(files, list) or any(not isinstance(p, str) or p.startswith("/") or "\\" in p or ".." in p.split("/") for p in files):
        errors.append("unsafe or invalid mirror_files")
        files = []
    if len(files) != len(set(files)) or not MINIMUM_MIRROR.issubset(files):
        errors.append("mirror manifest duplicates or omits binding files")
    for rel in files:
        if not (root / rel).is_file():
            errors.append(f"mirror file absent: {rel}")

    skill = (root / "SKILL.md").read_text(encoding="utf-8-sig")
    sop = (root / "SOP.md").read_text(encoding="utf-8-sig")
    agents = (root / "AGENTS.md").read_text(encoding="utf-8-sig")
    evolution = (root / "governance/EVOLUTION.md").read_text(encoding="utf-8-sig")
    registry = (root / "governance/RULE-REGISTRY.md").read_text(encoding="utf-8-sig")
    if not re.search(r"^name: wpai-constitution$", skill, re.MULTILINE):
        errors.append("skill name mismatch")
    if not re.search(rf'^\s*skill-version: "{re.escape(version)}"$', skill, re.MULTILINE):
        errors.append("skill-version mismatch")
    if "# WPAI Constitution" not in agents or "15 Section 0" not in skill or "one coherent" not in skill.casefold():
        errors.append("skill or law lost core loading/gate/evolution language")
    gate = re.search(r"^## 0\. Mandatory pre-delivery gate\n(.*?)(?=^## |\Z)", agents, re.MULTILINE | re.DOTALL)
    gate_numbers = re.findall(r"^\| (\d+) \|", gate.group(1), re.MULTILINE) if gate else []
    if gate_numbers != [str(number) for number in range(1, 16)]:
        errors.append("Section 0 must contain exactly 15 ordered checks")
    if "staged, not propagated" not in skill.casefold() or "later invocation" not in skill.casefold():
        errors.append("skill lost staged/frozen invocation boundary")
    if "GOV-FREEZE-001" not in evolution or "GOV-RATCHET-001" not in evolution:
        errors.append("governance lost freeze or quality ratchet")
    for rule in PROTECTED:
        if rule not in agents or rule not in registry:
            errors.append(f"protected rule missing from entry/registry: {rule}")
    errors.extend(craft_contract_errors(agents))
    errors.extend(resourcefulness_contract_errors(agents, skill, sop))
    errors.extend(quality_contract_errors(agents, skill, sop))
    errors.extend(completeness_contract_errors(agents, skill, sop))
    errors.extend(freeze_contract_errors(evolution, skill))
    errors.extend(review_slot_closeout_errors(evolution))
    errors.extend(mirror_verify_contract_errors(evolution))
    errors.extend(director_delegation_errors(evolution, sop))
    errors.extend(document_version_errors({"AGENTS.md": agents, "SOP.md": sop, "governance/EVOLUTION.md": evolution}, version))
    errors.extend(readme_tool_errors((root / "README.md").read_text(encoding="utf-8-sig"),
                                     sorted(p.name for p in (root / "tools").glob("*.py"))))
    manifest_path = root / "evolution/proposals/manifest.json"
    if manifest_path.is_file():
        errors.extend(candidate_id_registry_errors(manifest_path.read_text(encoding="utf-8-sig"), registry))
    errors.extend(subprocess_env_contract_errors((root / "law/SECURITY.md").read_text(encoding="utf-8-sig")))
    errors.extend(unread_input_contract_errors((root / "law/COLLABORATION.md").read_text(encoding="utf-8-sig")))
    errors.extend(cache_link_contract_errors((root / "law/SPECIALIST.md").read_text(encoding="utf-8-sig")))
    errors.extend(integrated_resource_contract_errors((root / "law/ENGINEERING.md").read_text(encoding="utf-8-sig")))
    errors.extend(agent_telemetry_boundary_errors((root / "law/ENGINEERING.md").read_text(encoding="utf-8-sig")))
    errors.extend(reviewed_evidence_contract_errors(root))
    errors.extend(workflow_contract_errors(root))
    if "never counts" not in (root / "evolution/LEDGER.md").read_text(encoding="utf-8-sig").casefold():
        errors.append("ledger must say ledger-only edits never count")

    home_files = [root / "AGENTS.md", root / "SOP.md", root / "governance/EVOLUTION.md"] + sorted((root / "law").glob("*.md"))
    defined: dict[str, str] = {}
    for path in home_files:
        body = path.read_text(encoding="utf-8-sig")
        for rule in HEADING_ID_RE.findall(body):
            if rule in defined:
                errors.append(f"duplicate rule definition {rule}: {defined[rule]}, {path.relative_to(root)}")
            defined[rule] = path.relative_to(root).as_posix()
    for rule in PROTECTED - set(defined):
        if rule not in {"CONST-AUTH-001", "CONST-DEP-001", "CONST-DONE-001", "CONST-GATE-001"}:
            errors.append(f"protected rule has no detailed definition: {rule}")
    family_homes = {
        "ENG": "law/ENGINEERING.md", "TEST": "law/ENGINEERING.md",
        "DOC": "law/ENGINEERING.md", "DEP": "law/ENGINEERING.md",
        "PERF": "law/ENGINEERING.md", "SEC": "law/SECURITY.md",
        "OBS": "law/SECURITY.md", "VCS": "law/OPERATIONS.md",
        "REF": "law/OPERATIONS.md", "MIG": "law/OPERATIONS.md",
        "OPS": "law/OPERATIONS.md", "REL": "law/OPERATIONS.md",
        "LIFE": "law/OPERATIONS.md", "REV": "law/COLLABORATION.md",
        "AI": "law/COLLABORATION.md", "CTX": "law/COLLABORATION.md",
        "MEM": "law/COLLABORATION.md", "RND": "law/SPECIALIST.md",
        "IP": "law/SPECIALIST.md", "NET": "law/SPECIALIST.md",
        "LOW": "law/SPECIALIST.md", "HW": "law/SPECIALIST.md",
        "COST": "law/SPECIALIST.md", "GOV": "governance/EVOLUTION.md",
        "SOP": "SOP.md",
    }
    for rule, home in defined.items():
        expected_home = "AGENTS.md" if rule.startswith("CONST-") else family_homes.get(rule.split("-", 1)[0])
        if home != expected_home:
            errors.append(f"rule in wrong canonical home: {rule} in {home}")
        if rule not in registry:
            errors.append(f"active rule absent from registry: {rule}")

    docs = [root / rel for rel in files if rel.endswith(".md")] + [root / rel for rel in ("README.md", "CHANGELOG.md", "docs/ARCHITECTURE.md", "docs/SOURCE-INVENTORY.md", "evolution/LEDGER.md")]
    for path in docs:
        if path.is_file():
            errors.extend(local_links(path, root, path.read_text(encoding="utf-8-sig")))
    if (root / ".GENERATED-MIRROR.json").exists():
        errors.append("canonical root contains generated mirror provenance")
    try:
        tracked = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--cached", "-z"],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ).stdout
        if any(Path(item.decode("utf-8", errors="surrogateescape")).name == ".GENERATED-MIRROR.json" for item in tracked.split(b"\0") if item):
            errors.append("generated mirror provenance is tracked in canonical source")
    except (OSError, subprocess.CalledProcessError):
        pass  # Archive/fixture validation can run without Git metadata.
    return errors


def main() -> int:
    errors = validate()
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(f"PASS: WPAI Constitution source v{(ROOT / 'VERSION').read_text().strip()} validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
