# Changelog

## 7.20.0 — 2026-12-28

- `ENG-REPRO-001`: separate canonical decoded-payload verification from committed container-file integrity when cross-OS determinism claims cover rendered, compressed, or containerized artifacts (such as PNG/WebP images or compressed archives). Cross-OS determinism oracles pin a documented decoded payload representation rather than compressor- or encoder-dependent container bytes (e.g. zlib/deflate stream layout), while committed container file digests remain pinned for tamper detection. Four guarded phrases added to `tools/validate-source.py` and `tests/test_source_validation.py`.

## 7.19.0 — 2026-12-19

- `ENG-REPRO-001`: queued proposal 2 (cross-OS determinism pinning), whose full source text was located on 2026-12-19. A procedural or numeric result claimed to be identical across operating systems or CPUs is pinned with a platform-independent digest over a documented canonical serialization, never a hasher whose key changes per process such as Rust `DefaultHasher`. Libm transcendentals, library `floor` and `round`, and fused multiply-add contraction count as known nondeterminism unless replaced with explicit IEEE-754 arithmetic or proven to match. A golden mismatch must say whether it means an intentional algorithm change or cross-platform drift and document how to update the pins after a reviewed change; refreshing goldens only to make a divergent platform pass is not allowed. `REL-DETERM-001` still covers release-artifact rebuilds.
- `TEST-DOMAIN-001`: a cross-platform determinism claim uses the golden-hash controls in `ENG-REPRO-001`.
- Proposal register: `queued-2026-10-02` moves from pending to incorporated, so `tools/check-proposals.py --require-resolved` passes. Six guarded phrases make `tools/validate-source.py` fail if an adopted clause is removed.

## 7.18.0 — 2026-12-09

- `TEST-REGRESSION-001`: a change must not pass a check by defeating it. Weakening a test, assertion, validator phrase, threshold or CI step, adding a suppression, skip or test filter, making CI fail open, bypassing hooks, or removing lines from the checker that gates the same change needs a gate-change record in that change. An agent that cannot pass a check honestly leaves it intact, reports it OPEN and asks; it does not narrow the task, relabel work as deferred, accept its own trade-off or substitute an easier check without Director approval.
- `TEST-QUALITY-001`: expected values come from the contract or an independent oracle, not from the code under test or the same encoder/decoder pair; no mocks of the unit under test, no special-cased inputs, no production test-environment detection; wiring tests drive the wiring.
- Protected `CONST-QUALITY-001` (Director-reviewed, approved 2026-12-10 under `GOV-CHANGE-001` step 6): passing a check by weakening, bypassing or redefining it, or by narrowing the task so its hard part drops out, counts as skipping that check.
- New `tools/check-gate-integrity.py` (mirrored) screens a diff for unrecorded weakening against `GATE-CHANGES.json`; this repository runs it on pull requests. SOP stage 6 points to it.

## 7.17.0 — 2026-12-09

- Protected `DOC-SYNC-001` (Director-reviewed): status documents label historical evidence versus current contract and update current claims in the same change; documents about unmerged combinations name each change, record conflicts and never present the combination as accepted; measurements copied back by others keep the exact command, hardware and output label.

## 7.16.0 — 2026-12-09

- `AI-COORD-002`: concurrent writers of one deny-unknown schema add explicit defaults, keep unknown fields rejected and bring a moved integration branch in under `VCS-INTEG-001`; owners of a shared byte-level contract freeze it in one reviewed note naming stable bytes, migration and who may change it.

## 7.15.0 — 2026-12-09

- `TEST-DOMAIN-001`: paired memory layouts need field-order evidence and GPU-facing changes state whether GPU validation ran; tick, timing and motion claims are tested through the shipped frame or tick function at the production timestep, above and at the tick rate and with a hitch, with multi-axis substep moves and across the claimed input range; rare-band thresholds must be reachable in the measured distribution.
- `TEST-REGRESSION-001`: loadable fixtures take format versions from the live constant or production writer; each compatibility axis gets its own fixture.

## 7.14.0 — 2026-12-09

- `SEC-SUPPLY-001`: each SHA-pinned action or dependency records the tag or release it stands for and is verified to resolve to that commit.
- `REL-HARDEN-001`: a new or changed release workflow needs a successful non-publishing dry run before it merges; a release counts as proven only when an independently downloaded copy of the published object matches the built artifact.

## 7.13.0 — 2026-12-09

- `VCS-INTEG-001`: a CI workflow is not a merge barrier until branch rules require its checks (exact check names, rename and permission caps, no unobserved protection claims); a stacked PR names its prerequisite; a conflict resolution that replaces a loop with a step function moves every per-iteration action and tests it.
- `VCS-HISTORY-001`: director-authorized squash retargeting with `rebase --onto` and `--force-with-lease` on the dependent branch only; confirm a rebase cutoff is an ancestor first.

## 7.12.0 — 2026-12-09

- The proposal register gains a `rejected` disposition (`tools/check-proposals.py`, `GOV-ARCHIVE-001`); unknown dispositions still fail.
- First decisions on the private queued batch (`evolution/proposals/README.md`, `manifest.json`): one item rejected as project work, two already covered, one deferred pending its source text, three pending Director review because they amend protected `DOC-SYNC-001`; items 12 and 13 recorded as missing.

## 7.11.0 — 2026-12-09

- Record the Human Director's standing delegation of this repository to Keeper under `GOV-CHANGE-001` (`governance/EVOLUTION.md`): Keeper is the single maintainer and integrator and may merge, version, tag and release changes that weaken nothing. Anything that loosens safety, security, a protected rule, the Director's authority or the delegation's scope still needs the Director's explicit yes; step 6 is unchanged. `SOP.md` Stage 9 now points to this record for release approval of non-weakening Constitution changes only; every other separately approved item is unchanged. Guarded by `director_delegation_errors`.
- `DOC-SYNC-001`: `README.md` now documents `check-branch-names.py` (including `--closeout`), `check-branch-budget.py`, `check-frozen-load.py --from-git` and `distribution/sync.py --verify-only`. `readme_tool_errors` fails when any shipped tool or audit mode is undocumented.
- Versioning: the `**Version:**` headers of `AGENTS.md`, `SOP.md` and `governance/EVOLUTION.md` (previously 7.0.0, 3.5.0 and 1.0.0) now state the pack version, as `governance/EVOLUTION.md` Versioning now says. `document_version_errors` enforces it.
- `governance/RULE-REGISTRY.md` lists the never-adopted candidate IDs `TEST-CULL-001`, `TEST-PAYLOAD-001` and `TEST-SAMPLE-001` (consolidated into `TEST-QUALITY-001` by the v6.23.0 review) so they cannot be reused. `candidate_id_registry_errors` fails on any unregistered ID in the proposal register.

## 7.10.0 — 2026-12-08

`TEST-PARITY-001` (`law/ENGINEERING.md`) now covers a check whose oracle is a pinned historical Git object: it must run from a shallow checkout by fetching exactly the pinned commit into a disposable repository that leaves the caller's clone unchanged, perform no fetch in a full-history clone, and fail closed naming the missing SHA instead of surfacing as a content regression or a misleading missing-path error. `tests/test_proposal_reviews.py` implements and tests this (`pinned_repository`), and `tools/validate-source.py` plus `tests/test_source_validation.py` guard the clause.

## 7.9.0 — 2026-12-08

Added lossless content-digest integrity rules to `REL-DETERM-001` (`law/OPERATIONS.md`) requiring raw lossless byte hashing with unambiguous length-prefixed framing and domain separation, prohibiting lossy normalization before hashing (such as stripping `\r`/`\n`), and requiring newline/binary/delimiter negative controls; guarded in `tools/validate-source.py` and `tests/test_source_validation.py`.

## 7.8.0 — 2026-12-08

Added `TEST-PARITY-001` (`law/ENGINEERING.md`) requiring differential or cross-repo parity claims to check out reference baselines at a pinned commit SHA and fail closed in CI if missing or skipped, preventing silently skipped optional sibling tests from counting as green parity proof; guarded in `tools/validate-source.py` and `tests/test_source_validation.py`.

## 7.7.0 — 2026-12-07

`GOV-FREEZE-001` (`governance/EVOLUTION.md`) and `tools/check-frozen-load.py` now provide `--from-git` mode (`python tools/check-frozen-load.py --sha <SHA> --from-git`) so downstream repositories pinned to an immutable ancestor commit can verify the commit and all `SOURCE.json` `mirror_files` blobs directly from Git objects without detaching `HEAD` or spawning a temporary worktree.

## 7.6.0 — 2026-12-07

`VCS-CLEAN-001` and `tools/check-branch-names.py` now provide `--closeout` mode (`python tools/check-branch-names.py --repo OWNER/NAME --closeout`) to fail if an unretired `staging` branch or any branch other than `main` remains after closeout.

## 7.5.3 — 2026-12-07

`MIG-CLEAN-001` now requires pre-deletion backup verification against the live hosting API (reachability and visibility), inventorying gitignored user data, credentials, and sibling/detached worktrees inside clean trees, vaulting secrets off-remote, and confirming exact remote SHAs and archive digests prior to deletion.

## 7.5.2 — 2026-12-05

A job step that keeps running after a non-zero command does not close that failure. A later command in the same step is not proof the earlier command passed (`TEST-OBSERVE-001`).

## 7.5.1 — 2026-12-05

`TEST-OBSERVE-001` now says a pass of a different entry point, process, or backend does not close an observation about another. A green browser studio does not close a Node worker timeout, and the reverse is also open.

## 7.5.0 — 2026-12-04

An observed timeout, race, leaked resource, failed cleanup, or non-deterministic stop stays open until its cause is identified and a check fails if that cause returns. A later green repetition, including on another machine or CI runner, does not close it (`TEST-OBSERVE-001`).

## 7.4.0 — 2026-12-04

Audit product-repository branch-budget enforcement. `tools/check-branch-budget.py --repo OWNER/NAME` fails when automatic head-branch deletion is off or no active creation ruleset excludes exactly `refs/heads/main` and `refs/heads/staging` without bypass actors. Legal branch names remain a separate audit.

## 7.3.0 — 2026-12-04

Audit product-repository branch names. `tools/check-branch-names.py --repo OWNER/NAME` fails when any remote branch is outside `main` and `staging`. It does not replace the constitution ruleset audit.

## 7.2.0 — 2026-12-03

Require shared-desktop installation checks to demonstrate preservation of existing sessions and files.

## 7.1.0 — 2026-12-03

- Add `--verify-only` read-only canonical-equivalence verification to `distribution/sync.py` and document it in `GOV-MIRROR-001` (`governance/EVOLUTION.md`), checking installed mirror commit, version, exact `SOURCE.json` file inventory, canonical blob bytes, and absence of unfinished installer journals without mutating target directories.

## 7.0.0 — 2026-12-02

Migrate workflow records to schema 2, verify Git closeout remotely, distinguish destination acceptance and reject incomplete branch-rule evidence.

## 6.29.1 — 2026-12-02

- Publish the reproducible closure assessment of 6.29.0 in docs/GIT-GOVERNANCE-CLOSURE-AUDIT.md. Runtime policy is unchanged.

## 6.29.0 — 2026-12-02 (candidate)

- Require publication of durable authorized work, commit-pinned review, serial staging and zero open PRs at successful closeout. Audit both obsolete and arbitrary branch names.

## 6.28.0 — 2026-12-01 (candidate)

- Strengthen `PERF-BUDGET-001` in `law/ENGINEERING.md` to prevent proxy
  telemetry substitution in agent/provider efficiency benchmarks: require
  token and cost claims to be measured at the whole-task provider-telemetry
  boundary rather than caller-facing tool-call counts, serialized wire bytes,
  context-window occupancy snapshots, shared rolling quota windows, or client
  list-price estimates, and require exact-version token partition inclusion
  rules to be verified before aggregating or comparing runs.
- Add `agent_telemetry_boundary_errors` in `tools/validate-source.py` and
  mutation/borrowing/reflow tests in `tests/test_source_validation.py`.

## 6.27.0 — 2026-12-01 (candidate)

- Clarify `GOV-CHANGE-001` (`governance/EVOLUTION.md`), `SOP.md` Stage 10,
  `SKILL.md`, and `tools/validate-source.py` at the Human Director's
  direction: when a routine review-slot PR passes required `validate`
  status checks without changing any protected rule, complete its `--merge`
  integration, `codex/constitution-review` retirement, accepted-`main`
  verification, and mirror sync in the same invocation instead of leaving
  an open PR blocking the review slot.

## 6.26.0 — 2026-11-29 (candidate)

- Strengthen `SEC-PRIV-001` in `law/SECURITY.md` with an operational
  subprocess-environment rule: wrappers and execution hosts invoking external
  tools must construct child environments from explicit per-executable
  allow-list profiles rather than denylist copies of `os.environ`, keeping
  ambient host and sibling-tool secrets out of child processes by default.
- Add `subprocess_env_contract_errors` in `tools/validate-source.py` and
  mutation/borrowing tests in `tests/test_source_validation.py`.

## 6.25.0 — 2026-11-29 (candidate)

- Add Antigravity's shared global skill target (`~/.gemini/config/skills/wpai-constitution`)
  to `SOURCE.json` default mirrors, recovery examples, architecture notes, and
  `tools/validate-source.py` guards so `python distribution/sync.py --ref main`
  updates Grok, Codex, and Antigravity mirrors together without leaving
  Antigravity stale.
- Extend `tools/check-adoption.py` (`MIG-CLEAN-001`) and `tools/inventory_copies.py`
  to cover Antigravity and Claude instruction/config surfaces: bounded ignored
  `.gemini`, `.agent`, `_agents`, and `_agent` directories, `GEMINI.md`
  instruction files, and `CLAUDE.md`/`GEMINI.md` pre-pack backups, without
  recursing into ignored runtime caches.

## 6.24.0 — 2026-11-23 (proposal)

- Make the existing SOP explicitly mandatory in every invocation and mode,
  with all ten stages accounted, observable exits, acceptance-to-evidence
  mapping and re-entry after scope/candidate/environment changes. Review
  precedes publication; final closeout follows authorized delivery and evolution.
- Add a compact task-record format and offline checker for omitted stages,
  unresolved criteria, stale candidate evidence and evidence-class substitution.
  Source checks now guard workflow structure and entrypoint routing.
- Keep small tasks proportionate, director stop/authority controlling and
  invocation freeze unchanged. No host adapter is installed, no new law is
  applied retroactively, and record validity never proves real execution.

## 6.23.0 — 2026-11-23 (candidate)

- Resolved the remaining proposal backlog against current law: nine public
  and two local proposals now strengthen evidence at shipped-code, lifecycle,
  worker, action, approval and integration boundaries. Three narrow measurement
  proposals share the existing `TEST-QUALITY-001` home. Added `VCS-INTEG-001`
  for fetched-base and combined-merge verification; protected definitions and
  invocation-freeze behavior remain unchanged.
- Reviewed two foreign-freeze variants as superseded by existing source and
  continuity rules, and confirmed four historical closures. All 17 entries
  have decisions, rationale and canonical homes. Original public patches are
  preserved byte-exact in the proposal archive; private staged work stays private.
- Added offline proposal-register validation, CI integration and scoped source
  guards/mutation tests. Moving evidence into an archive cannot by itself
  satisfy review, acceptance or an empty-queue claim.

## 6.22.0 — 2026-11-23 (candidate)

- Enforced the director's one-or-two branch budget: `main` plus one serial
  review slot. `VCS-CLEAN-001` now requires branch inventory, verified recovery
  of unmerged work, race checks, retirement after merge and live confirmation.
  `GOV-CHANGE-001` and the loader route occupied slots into apply-ready
  proposals instead of creating branches per call. A read-only live audit
  checks count, automatic deletion and the effective creation restriction.
- Preserved nine existing public proposals as exact, hash-indexed unaccepted
  patches. Six open PRs can be retired without accepting their law; original
  Git tips and unpublished local work retain verified private recovery.

## 6.20.0 — 2026-11-09 (candidate)

- Expanded protected `CONST-COMPLETE-001` from a table-only slogan into an
  operational rule: a parent screen, section, package, or module is not
  complete because it exists. When a specification enumerates named
  player-facing controls, fields, or surfaces, each named item is an
  independent acceptance unit. Shipping the parent without a named control is
  incomplete unless that gap is recorded as an unmet acceptance item.
  Definition of Done and Section 0 item 1 fail a delivery that presents an
  enumerated surface as done while a named control is missing. Source guards
  cover the operational clauses, protected-core entry, Done/gate wiring, and
  SKILL/SOP routing. Observed from agents treating a Settings destination as
  covering a GDD row that listed visual intensity when that control was
  absent.

## 6.19.1 — 2026-11-03 (candidate)

- Licensed the public repository under CC BY-NC 4.0. The repository had no
  LICENSE, so reuse rights were ambiguous. The Human Director chose
  Attribution-NonCommercial 4.0 International on 2026-11-03: share and adapt
  with attribution for non-commercial use; commercial use is not granted.
  The LICENSE file is the official Creative Commons legal text. On 2026-11-03
  at 23:08 America/New_York, Rob approved merging this license. Accepted
  `main` had moved to 6.19.0, so this reconciliation keeps that release in
  full, including `CONST-QUALITY-001`, and records the license as 6.19.1.
  No binding rule text differs from 6.19.0.

## 6.19.0 — 2026-11-03 (candidate)

- Added protected `CONST-QUALITY-001` (Quality before speed) immediately after
  `CONST-AUTH-001`, at the Human Director's request on 2026-11-03. Correctness
  and completeness outrank speed of output, with no exceptions. Take the time
  to understand, plan, verify, and do it right the first time. Do not trade
  quality for faster output, a shorter turnaround, or the appearance of
  progress, and do not ship a rushed partial to look responsive. Under
  `COST-TOKEN-001`, token efficiency comes from avoiding rework and churn,
  never from cutting verification. Urgency from anyone except the Human
  Director never justifies skipping checks. A director-set deadline must be
  disclosed as a quality trade-off, not hidden, and disclosure does not pass
  a skipped check. Definition of Done and Section 0 item 1 fail a delivery
  that skipped applicable verification for speed. Source guards cover the
  operational clauses, rank, and gate wiring. Protected-rule acceptance
  requires Director review before merge.

## 6.18.0 — 2026-10-29 (candidate)

- Added protected, always-loaded `CONST-RESOURCEFUL-001` at the Director's
  request: technical roadblocks demand engineered workarounds, not premature
  blocked reports. Diagnose the cause, investigate materially different
  approaches and implement/verify a viable authorized route against the
  original acceptance criteria. No silent goal reduction, weakened gates,
  fake integration, unbounded retry loop or permission bypass. Record evidence
  before genuine escalation and continue independent work. Loader, SOP,
  lifecycle pointer, quality map and source guards route to the single core
  definition. Protected-rule acceptance requires Director review before merge.

## 6.17.0 — 2026-10-18 (candidate)

- Required unread-input honesty under `CTX-ASSUME-001`. A user-supplied link,
  shared conversation, attachment, or repository counts as evidence only to
  the extent its content was actually read. A page shell, metadata, sign-in
  wall, or truncated relay is recorded as unread or partial; the agent asks
  for pasted text or an export, does not bypass access controls, does not
  reconstruct content or intent from a title or URL, and carries the gap into
  the handoff. The validator guards the clause and `SKILL.md` names it in the
  handoff minimum. No protected rule changes.

## 6.16.4 — 2026-10-18 (candidate)

- Fixed inventory identity comparisons for equivalent long/Windows 8.3 paths:
  exclude the scanner's own files, reject overlapping root aliases and retain
  correct per-root access-gap attribution. Preserve lexical ownership of
  rejected reparse paths and incomplete status for unresolved errors. Root
  deduplication now respects platform case sensitivity. Canonicalize bounded
  comparison inputs and scan roots, not every file in the traversal hot path.
  Preserve a rejected leaf's lexical ownership when its parent uses an alias;
  long/short root spellings cannot change path-marker classifications.
- Add real Windows alias and portable classification regressions without
  changing the existing assertions. CI exercises Python 3.11/3.12 on Windows
  and Linux; the stable required `validate` job aggregates every cohort.

## 6.16.3 — 2026-10-16 (candidate)

- Extended adoption text scanning to native/JVM sources, shell entry points,
  and related source/build languages. Retired-law references in compiled CLI
  help no longer disappear solely because their file suffix was omitted.
  Git and filesystem fixtures retain size limits, binary exclusion, canonical
  URL acceptance, and existing path checks. This is literal-source coverage,
  not proof of dynamic data flow or installed consumer behavior.

## 6.16.2 — 2026-10-15 (candidate)

- Changed the evolution guard from a filename check to committed-content
  comparison. Synchronized release-version fields, JSON formatting, and
  unchanged-content renames cannot satisfy evolution alone. Git fixtures
  cover merge-base drift, negative paths, and preservation of meaningful
  Markdown/code whitespace. Passing output explicitly requires semantic
  review; the tool does not certify usefulness or widen workflow-only scope.

## 6.16.1 — 2026-10-15 (candidate)

- Fixed adoption scanning through linked ancestors of Git-listed files.
  Each candidate's components are checked outermost-first before content is
  read; symlinks and Windows reparse points leave explicit unresolved coverage.
  Ordinary leaf links no longer silently pass, and both audit modes reject
  linked project-root routes. Real junction/symlink regression fixtures cover
  the boundary; concurrent hostile directory replacement is not sandboxed.

## 6.16.0 — 2026-10-14 (candidate)

- Required end-to-end resource acceptance for host-plus-provider workflows on
  the intended corpus. Cold host usability, enabled file-type scope, and peak
  combined process use now matter alongside warm query speed. Configuration
  trials must be reversible, disclose hidden content, and cannot close the
  live gate when the user-facing host still fails to load (`PERF-BUDGET-001`).

## 6.15.0 — 2026-10-14 (candidate)

- Required generated artifacts to pass their actual consumer's discovery
  boundary: root location, ignore/exclusion rules, registration, and packaged
  paths. A valid but hidden file is not a delivered view. Preflight unsafe
  destinations, test rejection, and keep live acceptance open until the
  intended consumer visibly loads a valid artifact. This extends `ENG-FW-001`.

## 6.14.0 — 2026-10-14 (candidate)

- Required representation parity and provenance across derived indexes,
  graphs, retrieval, statistics, and visuals that claim a relationship. A
  supported source-link form cannot silently vanish downstream or be counted
  as an orphan. Consumer-level tests must exercise each form alone. This
  extends `ENG-FW-001` at its existing canonical home.

## 6.13.0 — 2026-10-14 (candidate)

- Required a bounded freshness and stale-path recovery contract for
  agent-facing file indexes. Owned writes invalidate immediately; external
  removals cannot leave supposedly current links; additions and edits become
  visible within a stated bound or explicit refresh. Tests must exercise
  create, edit, delete, installed-consumer behavior, and realistic refresh
  cost. This extends `ENG-FW-001` rather than introducing duplicate law.

## 6.12.0 — 2026-10-14 (candidate)

- Added an explicit, bounded filesystem adoption audit for ignored or
  standalone project directories without their own Git root. It inspects
  first-party source and built output regardless of a parent ignore rule,
  excludes named dependency caches, and refuses a clean result when a link,
  nested repository, or scan limit leaves coverage unresolved. The default
  exact-Git-root audit remains unchanged.

## 6.11.0 — 2026-10-14 (candidate)

- Closed a migration evidence gap for agent-facing context providers. Project
  adoption now includes hooks and tool-emitted onboarding responses, with a
  probe of the installed entry point after process restart. Source changes or
  a clean static audit alone cannot establish that a live agent stopped
  receiving retired-law instructions.

## 6.10.0 — 2026-10-14 (candidate)

- Closed two residual-discovery blind spots: the all-drive inventory now
  recognizes `SOUL.md` and `AGENTS.md` pre-pack backups by filename even when
  their bodies lack scanner signatures; the project adoption audit checks
  ignored retired law in bounded agent-config locations without crawling
  arbitrary ignored dependencies or following links. A dated inventory must
  be refreshed before it can support an absence or cleanup claim.

## 6.9.0 — 2026-10-14 (candidate)

- Required a persistent class-transform cache to be linkage-complete.
  `LOW-CACHE-001` forbids returning a hit whose missing dependency was
  defined only as a side effect of the original transform, unless that
  dependency is defined before the hit is returned. Skipping only the class
  that names the missing type, while a cached caller of a symbol from the
  same pass remains a hit, is a defect. The source validator guards the
  rule text. `COST-CACHE-001` stays the home for an agent's working notes.

## 6.8.1 — 2026-10-14 (candidate)

- Corrected the live ruleset audit to classify a redacted bypass-actor field
  as unverified, not policy drift. Added CLI-level outage, redaction, drift,
  and passing-path tests so the tool cannot misreport missing evidence.

## 6.8.0 — 2026-10-14 (candidate)

- Added a read-only live audit of the canonical GitHub `main` ruleset. It
  detects missing or inactive PR, strict `validate`, force-push, and deletion
  gates, check-source spoofing, bypass actors, unintended approval requirements,
  and branch-target drift. API failure is reported as unverified, never a pass.

## 6.7.0 — 2026-10-13 (candidate)

- Required byte-exact reads of the frozen revision and made loader drift
  explicit. `tools/check-frozen-load.py` confirms a full-SHA checkout, an
  unmodified tracked tree, and raw-byte hashes for every binding file, and
  compares the running loader's `skill-version` numerically with the frozen
  law. GOV-FREEZE-001 demotes summarized page text to orientation, makes the
  frozen `SKILL.md` govern a stale or newer loader, and requires both facts in
  the handoff. The source validator guards the contract text.

## 6.6.1 — 2026-10-13 (candidate)

- Prevented overlapping mirror installations and offline recovery from racing
  the same target. Stable-order, non-blocking OS file locks cover every target
  through journal recovery, installation, verification, and cleanup. A real
  second-process test confirms that reordered, overlapping batches fail
  without changing generated content, then succeed after holder termination.
  Persistent empty lock files are reserved control files, not binding mirrors.

## 6.6.0 — 2026-10-13 (candidate)

- Made mirror installation recoverable across all targets in one invocation.
  The installer preflights every target, stages an undo journal before the
  first generated-file write, rolls back ordinary failures, and resumes an
  interrupted rollback or committed cleanup on the next same-target run.
  Recovery refuses post-interruption user edits and damaged backups. Fault-
  injection tests cover a failing second target, process interruption, and
  cleanup interruption. `--recover-only` works without GitHub access.
  Per-file replacement is atomic; simultaneous readers are not promised an
  instantaneous multi-file snapshot.

## 6.5.2 — 2026-10-13 (candidate)

- Corrected the retired-artifact audit to ignore tracked paths already deleted
  from the working tree but not yet staged. Such paths are not retained local
  copies; a migration can now be audited before staging its cleanup commit.

## 6.5.1 — 2026-10-13 (candidate)

- Closed a project-adoption audit blind spot: short retired `SOUL.md` and
  `SOULv2.0.0.md` files, pre-pack `SOUL.md`/`AGENTS.md` backups, and explicit
  claims that SOUL remains active law now produce findings. This prevents a
  false clean result after only the primary project pointer is migrated.

## 6.5.0 — 2026-10-12 (candidate)

- Separated inventory traversal completion from coverage. Final schema-3
  reports classify each named root as scanned, partial, or inaccessible and
  disclose the scanner's no-link policy. A scan with access errors still
  preserves its report but exits 2 with `INCOMPLETE COVERAGE`, rather than
  printing a misleading `PASS`. Existing schema-1 checkpoints remain
  resumable; older schema-2 reports remain readable with their errors treated
  as coverage gaps.

## 6.4.1 — 2026-10-12 (candidate)

- Corrected resumable inventory validation for multiple Windows drive roots.
  A queued directory on `D:` or `E:` now continues past a nonmatching `C:`
  root; an out-of-root or link-escaped frontier is still rejected. Added a
  cross-drive regression test so a long scan's checkpoint remains usable.

## 6.4.0 — 2026-10-12 (candidate)

- The local copy inventory now checkpoints completed directories atomically,
  prints progress, and resumes only with matching scan parameters. Interrupted
  scans cannot publish a partial final report or silently overwrite a prior
  report. The retained checkpoint and final `status: complete` distinguish
  recovery state from a completed inventory.

## 6.3.1 — 2026-10-12 (candidate)

- The project adoption audit now rejects GitHub workflow checkouts of the
  canonical repository without a literal 40-character commit pin and detects
  floating `main`/`master` raw-source URLs in workflows. This closes an SSOT
  drift path while leaving ordinary documentation links untouched.
- Documented the audit's static limit: dynamic source fetches and acceptance
  of a syntactically pinned SHA still require human/source verification.

## 6.3.0 — 2026-10-12 (candidate)

- Added protected `CONST-CRAFT-001` against AI slop across code, documents,
  designs, data, and media. Purpose-fit, substantive content, delivered-form
  inspection, and an independent or human review oracle are now explicit
  before a Done claim; superficial polish and volume cannot substitute.
- Connected the rule to the quality profile, Section 0 gate, source validator,
  and regression test without adding a parallel rule home.

## 6.2.1 — 2026-10-12

- Strengthened the read-only project adoption audit to identify old
  browser-stored SOUL text used as a live model system prompt, even when the
  old file is no longer present. Precisely marked, commit-pinned historical
  recovery instructions remain allowed so cleanup does not erase the
  rollback path.

## 6.2.0 — 2026-10-12

- Ported the useful, still-unmerged runtime integrity safeguards from legacy
  PR #10 into current one-home law: generated-content capacity and fallback,
  serialized/declarative asset closure, low-level lifecycle paths, mutable
  hot-path caches, intrusive diagnostic hygiene, and defensible performance
  attribution. These are scoped obligations, not a return to the 5.x loader.
- Clarified that a build, synthetic fixture, selected profiler stack, source
  package, or benchmark cannot stand in for the actual runtime consumer.

## 6.1.0 — 2026-10-12

- Added an end-to-end evidence-integrity profile: verify generated API claims
  against the installed stack, inspect test and CI diffs before trusting green
  status, reproduce review findings, recheck context after compaction, and
  withhold Done when a necessary independent oracle is unavailable. The
  profile scales depth to risk but explicitly forbids shortcuts.
- Added a read-only adoption audit for stale project consumers of vendored law
  (CI, manifests, scripts, UI, and full SOUL copies), distinguishing the
  canonical repository's legacy URL slug from the retired skill name.
- Require consumer and pinned-CI migration before declaring a project copy
  retired; this makes source provenance part of the same evidence chain.

## 6.0.0 — 2026-10-11

- Renamed the active law and loader **WPAI Constitution**; one repository
  snapshot now contains both skill and binding law.
- Consolidated the modular 5.1 pack and SOUL's 40 topics into a short root,
  scoped law files, one rule registry, and a ten-stage SOP.
- Kept the 15-point gate, intended-behavior tests, zero-warning standard,
  human authority, quality ceiling, frozen invocation, and meaningful
  evolution requirement; added exact evidence-stage language.
- Added a source-disposition record and recoverable migration gates instead
  of publishing private project copies or deleting unresolved variants.
- Changed mirror sync to a same-SHA file manifest with hashes and generated-
  file-only pruning; a legacy mirror is not silently overwritten or pruned.

## 5.2.5 — 2026-09-22

- Explicit pack-root validation and separation of canonical skill source from
  the old local binding pack. Historical 5.x detail remains in Git history.
