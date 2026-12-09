---
name: wpai-constitution
description: >
  Apply and evolve the WPAI Constitution from its canonical GitHub source. Use
  for WPAI delivery, Section 0 gates, constitutional self-audits, adoption into
  a project, source consolidation, or a direct request to use the Constitution.
  Each top-level call must produce one meaningful Constitution improvement.
metadata:
  short-description: "Apply and evolve WPAI Constitution"
  skill-version: "7.12.0"
  canonical-source: "MrWizard94-Compile/Agents-Constitution"
---

# WPAI Constitution skill

The accepted `main` of
[the canonical repository](https://github.com/MrWizard94-Compile/Agents-Constitution)
is the single editable source for this skill and its binding law. The skill is
a loader and executor, not a second constitution. Installed folders are
generated mirrors, never authority. The source identity and distribution
manifest live in `SOURCE.json`.

## Start each top-level call

1. Resolve the full SHA of accepted GitHub `main`, or a director-named
   accepted release. Validate `SOURCE.json`, `VERSION`, and the file manifest;
   record the SHA. The source revision is frozen for this call. If this
   loader's `skill-version` differs from the frozen `SOURCE.json`, follow the
   frozen `SKILL.md` and disclose both versions (GOV-FREEZE-001). If GitHub is
   unavailable, use only a previously verified mirror, disclose degraded
   sync, and do not claim freshness.
2. Read `references/always-load.md`, `AGENTS.md`, `SOP.md`, and
   `governance/EVOLUTION.md` from that **same** revision. Read relevant `law/*`
   files using the matrix in `AGENTS.md`. Read the project's own instructions
   for mission, stack, and acceptance criteria. Do not substitute an adjacent
   folder, old pack, web search result, or summarized page text for binding
   law. Read it byte-exact: a checkout of the frozen SHA confirmed with
   `tools/check-frozen-load.py`, or a hash-verified sync (GOV-FREEZE-001).
3. Identify the user-approved scope, current state, dependencies, risks,
   checks, and necessary authority. For a broad refactor, migration, or
   cleanup, make a concise plan with rollback before mutating state. Establish
   the risk-scaled quality profile in `SOP.md`; a missing required check is a
   named acceptance gap, never a shortcut to Done.
   When a technical roadblock appears, apply `CONST-RESOURCEFUL-001` in
   `AGENTS.md` before declaring work blocked; it grants no new authority.
   Apply `CONST-QUALITY-001` before optimizing for turnaround: correctness and
   completeness outrank speed, and an applicable check is not skipped to look
   faster.
   Apply `CONST-COMPLETE-001` when a specification enumerates named
   player-facing controls: each named item is an independent acceptance unit.
4. Execute `SOP-EXEC-001` in `SOP.md` in every mode, for every invocation.
   Account for all ten stages and maintain its scaled run record from intake
   through final closeout. Follow its stage exits, iteration and resumption
   rules; reading the SOP alone does not satisfy execution. For non-trivial
   work, validate the record with `tools/check-workflow-record.py`; its guide
   is `references/workflow-record.md`. Preserve production completeness,
   intended-behavior tests, root-cause warning repair and documentation.
   A worker contributes assigned evidence to the integrator's invocation record.
5. Before claiming a delivery, score all 15 Section 0 checks in `AGENTS.md`.
   Any applicable FAIL stops the completion claim. Report verification limits
   plainly; tests do not prove deployment or physical acceptance.
6. Satisfy the single evolution obligation below, account for authorized
   publication and final-state verification under SOP stages 9–10, then
   report its exact canonical status in one line. An audit or proposal may
   be complete while its adoption remains explicitly unaccepted.

## Exactly one meaningful evolution obligation

Every top-level call using this skill **MUST** produce one coherent,
meaningfully useful change to the WPAI Constitution. A coherent change may
touch related law, tool, test, and documentation files. The evolution subtask
does not recursively start another top-level call. A change authored now
cannot govern this call; it is eligible only after acceptance on `main` and a
later invocation.

Choose an observed, generalizable failure, ambiguity, inefficiency, or
quality gap. State what future behavior changes, why it is useful, and how a
test or review could falsify it. Search for the existing canonical home
before adding a rule. Preserve safety, human authority, protected quality
rules, and one-home ownership. A version bump, timestamp, ledger/changelog
entry, typo, cosmetic edit, duplication, or renaming alone does **not** count.

Implement and validate the change in the authorized serial staging slot
under `GOV-CHANGE-001` and `VCS-CLEAN-001`; an occupied slot requires a queued
apply-ready proposal, not another branch. Update the ledger
and version as supporting evidence. Submit a PR to the canonical repository;
do not race direct edits to `main`. Merge only under the review conditions in
`governance/EVOLUTION.md`—when a routine review-slot PR passes required checks
and changes no protected rule, complete its merge, branch retirement, and
mirror sync in the same invocation instead of leaving an eligible green PR
open—then verify the accepted SHA and sync mirrors.
If publication is explicitly suspended or no authorized publication route exists, produce a complete
validated apply-ready change and report **staged, not propagated**; never
pretend the SSOT changed. Do not make unrelated external changes merely to
fulfill evolution.

## Modes

| Signal | Mode | Required result |
|---|---|---|
| Default implementation or delivery | Enforce | Completed work, Section 0 evidence, evolution status |
| Section 0 or pre-delivery gate | Gate | 15 PASS/FAIL/N/A scores and 3–12 line audit |
| Adopt into project | Adopt | Project pointer, consumer audit, pinned CI source; no law fork |
| Self-audit or verify Constitution | Self-run | Source validator, tests, links, and concrete findings |

All modes use the same SOP; a mode selects the deliverable, never an exemption
from workflow execution. All modes owe one meaningful evolution for a top-level
call. The director can limit a task to analysis; the resulting durable assessment follows SOP Stage 9.

For adoption or cleanup, run `python tools/check-adoption.py <project-root>`
from a verified source checkout after updating project pointers, CI, and
manifests. Resolve all findings before removing an old pack or claiming that
the project has no shadow law. The audit also identifies retired `SOUL.md`
pointers and pre-pack backups even in bounded ignored agent-config directories,
plus explicit declarations that `SOUL.md` is still active law; preserve
recoverability in Git history while retiring working-tree
copies. A clean static audit does not replace a review of indirect consumers.
When the exact project directory is not its own Git root, use
`python tools/check-adoption.py <project-directory> --filesystem` instead of
auditing its parent repository as a substitute. This explicit mode includes
first-party and built files, excludes known dependency caches, and reports
linked or nested repository paths as unresolved coverage.
The audit checks literal canonical source pins in GitHub workflows; review
dynamic fetches separately and verify that the pinned SHA was accepted on
`main`. A syntactically pinned but unvalidated commit is not enough.
For agent hooks or onboarding tools, inspect a response from the installed
entry point after restart; source edits and a green static audit cannot prove
that a long-running process stopped telling agents to load retired law.

## Runtime and quality checks

For a third-party-assembled runtime, inventory declared and embedded
dependencies and compatible versions. Obtain missing artifacts from
authoritative sources with integrity data when available. Test a repaired
third-party fixture without the product under test before attributing its
failure or success. Separate first independent load failures from cascades.
A copied dependency or catalog scan is not runtime acceptance; relaunch and
exercise the relevant flow.

For generated or serialized content, declarative assets, low-level hooks,
mutable hot-path caches, and intrusive diagnostics, apply the scoped consumer
and lifecycle checks in `law/ENGINEERING.md`, `law/SECURITY.md`, and
`law/SPECIALIST.md`. Keep source, packaged bytes, live consumer behavior,
and performance attribution separate; none proves the others by itself.
For an agent-facing context index over externally mutable files, verify its
freshness and stale-path recovery contract through the installed consumer,
not only through direct source tests (`ENG-FW-001`).
For a graph or retrieval projection, test each supported source-link form
independently at the consumer boundary; a resolver accepting a link does not
prove that its edges, backlinks, or statistics include it (`ENG-FW-001`).
For a generated view or other consumer-discovered artifact, preflight its
destination against that consumer's root and exclusion rules, then verify a
valid artifact from the consumer itself (`ENG-FW-001`).
For a host plus plugin or agent-provider workflow, measure cold usability and
combined resource use on the intended corpus; a fast warm provider query does
not prove the host is usable (`PERF-BUDGET-001`).

When the user requests a final, professional, or production-ready result,
target the highest quality reasonably achievable within the authorized scope
and actual constraints on the first serious delivery. Do not knowingly reserve
an available material fix for a later polish pass. Before handoff, ask whether
any known, presently fixable defect remains and whether inspection occurred
at the strongest available level.

## Handoff minimum

State what changed and why, source SHA (naming any loader-version mismatch or unverified-law reading), any user-supplied input left unread or partial (`CTX-ASSUME-001`), changed paths, exact verification and
its limits, unresolved risks, and next human action. Distinguish source QA,
package, install, runtime, physical acceptance, and publication. Include a
compact `Skill evolution:` line naming the meaningful change and whether it
is staged, in PR, or accepted on canonical `main`.
Include the SOP run-record location or compact stage accounting; disclose any
open stage or acceptance item and the next safe action. For a completed
non-trivial top-level scope, use `tools/check-workflow-record.py <record> --require-complete`
and independently inspect its cited evidence. A checker pass cannot certify
that tools were run, approve an action, or prove live client compliance.
