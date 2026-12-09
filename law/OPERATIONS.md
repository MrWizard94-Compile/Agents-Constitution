# Version control, migration, release, and cleanup

**Status:** Binding for repository mutation, migration, refactor, release,
deployment, project lifecycle, or destructive cleanup.

## Change control

### VCS-ATOMIC-001 — Coherent commits

Every durable deliverable within the authorized task and canonical repository scope MUST be reviewed, validated, committed, pushed and verified at its exact remote SHA under SOP Stage 9. Use intention-revealing commits that leave their affected tree buildable.
Stage exact paths, inspect the staged diff, and keep unrelated user changes
out of the commit. Do not treat the workspace root as one monorepo when
projects have independent Git roots.

### VCS-MSG-001 — Explain the intent

Commit messages describe what changed and why. Include relevant verification
and known risk in the handoff or PR.

### VCS-CLEAN-001 — No residue

Keep temporary files, caches, generated reports, credentials, and backup
artifacts out of release commits unless they are intentionally versioned
evidence. Inspect the package before publication.

Only `main` and optional `staging` are permitted. Two branches is the absolute maximum. Before creating a branch, fetch
and inventory existing branches and open PRs; reuse an available review slot
or queue the proposal as an explicitly unaccepted artifact. Do not create a
branch per agent, retry, continuation, or completed invocation indefinitely.

A product repository is held to those same names. `python tools/check-branch-names.py --repo OWNER/NAME` reads the hosting API and fails when any branch name is outside `main` and `staging`. At closeout, `python tools/check-branch-names.py --repo OWNER/NAME --closeout` fails unless only `main` exists, catching an unretired `staging` branch or any leftover ref. It does not require a creation ruleset, and it does not create or delete refs. Names that are already legal do not prove the budget is enforced. `python tools/check-branch-budget.py --repo OWNER/NAME` fails unless automatic head-branch deletion is enabled and an active branch ruleset excludes exactly `refs/heads/main` and `refs/heads/staging`, includes `~ALL`, contains only a creation restriction, and has no bypass actors. It does not list or delete refs. `tools/check-branch-policy.py` remains the ruleset audit for this constitution repository only. Skipping either product audit is not permission to keep another branch or to leave creation unrestricted.

After merge, retire the completed remote branch and stale local references.
Before retiring an unmerged branch, preserve its exact tip and unique work in
a verified, restorable Git bundle or another director-approved recovery
artifact; record its disposition and retain reviewable pending proposals.
Deletion is not acceptance. Never merge unreviewed law, discard dirty work,
force-push, or weaken branch protections to meet a count. Recheck branch tips
immediately before deletion and stop if another writer changed them.
Confirm the final remote count and cleanup settings through the hosting API;
a local branch listing or deletion request alone does not prove cleanup.

### VCS-HISTORY-001 — Preserve history

No reset, rebase, force-push, squash, or replacement of shared or unrelated
history without explicit direction. Preserve dirty worktrees and unpublished
commits. Use the serial staging slot and recoverable checkpoints for large changes.

When the director has authorized rewriting a dependent branch after its
prerequisite PR was squash-merged, retarget it with
`git rebase --onto <squash-commit> <previous-prerequisite-head>` so the
pre-squash commits are not replayed. On a conflict inside prerequisite
content, keep the squash result. Update only that dependent PR branch, with
`--force-with-lease`. Before any `git rebase --onto <newbase> <cutoff>`,
confirm the cutoff is an ancestor of the branch being moved; if it is not,
rebase onto the new base directly. Do not fetch an unrelated cutoff and drop
commits to make the rebase succeed.

### VCS-INTEG-001 — Current base and combined integration

For direct push and protected PR integration alike, match the reviewed source and current remote base to the proposed result and validate the combined changes before integration. Recheck the accepted tree afterward.

A hosting provider's mergeable, clean or blocked flag is not evidence that
a branch contains its base tip. Before calling a PR current, fetch that base
and head and record ahead/behind counts. A status cached before the base moved
does not count; a green pre-merge head check does not cover the merged result.

When shared history must be preserved, bring the base in with a merge commit.
Do not rebase, squash or force-push merely to make a branch look current
(`VCS-HISTORY-001`). Resolve conflicts to preserve both sides' intended
behavior unless the director chose otherwise, then verify the merged result.

Pairwise cleanliness does not prove that a set of PRs integrates. Before
recommending a merge order or merging the set, integrate those heads locally
on the fetched base without publishing that integration ref and run required
checks. Report conflicts and failures appearing only in combination. This
check does not authorize merge, approval, tagging, release or settings changes;
those actions must be separately authorized.

A CI workflow is not a merge barrier until the hosting branch rules require
its checks. A handoff that relies on CI gating names the exact required check
names, says whether they are required now and, if not, the human step that
would require them. After a job rename, name the old and new check names
until the rule is updated. Name any owner or organization setting that caps
workflow token permissions. Do not claim that branch protection, a required
check or publishing works without observing it.

A PR cut from another unmerged PR names and links its prerequisite, states
that it merges only after that prerequisite, and notes that its diff against
the default base includes the prerequisite's commits until then.

When a conflict resolution replaces an inline loop with one step function,
move every per-iteration action from the old loop into that function in the
same resolution; an action left beside the deleted loop is dropped without a
compile error. Cover each moved action with a test that calls the step
function, including a frame that drains zero ticks and a frame longer than
the hitch cap.

## Refactor and migration

### REF-PLAN-001 — Plan broad refactors

Map components, contracts, rollback, compatibility, migration, and tests
before a cross-cutting change. Keep the plan short enough to be useful.

### REF-GREEN-001 — Working checkpoints

Keep each logical checkpoint buildable with clean affected tests and
analysis. After a broad refactor, verify core runtime flows and update
documentation.

### REF-SAFE-001 — Observable behavior

Preserve behavior unless the director requests a deliberate change.
Compatibility adapters, feature flags, and parallel paths are tools when
they reduce actual migration risk; do not add them as permanent complexity.

### MIG-INV-001 — Inventory before replacing

List old and new APIs, data, behavioral differences, consumers, source
copies, and ownership. Record hashes and provenance for duplicate copies.
Classify each as canonical, active project law, generated mirror, historical
archive, transient cache, or unresolved. Never delete an unresolved copy.

### MIG-FEEL-001 — Preserve the experience

Port the intended semantics, performance profile, and user or player feel.
Document and test intentional divergences.

### MIG-NOTES-001 — Decision record

Maintain a concise source-linked mapping of old to new behavior, remaining
risks, rollback, and acceptance gates. Do not leave silent migration debt.

### MIG-VERIFY-001 — Core flow first

A clean build is preparation. Exercise the core user/runtime flow before
secondary polish and before claiming the migration accepted.

Each named acceptance action is its own evidence unit. A key, click, visible
surface or relaunch passes only from evidence of that action and its observable
result. A log line, fixture or timer hook that emits a related token from
another path does not satisfy the action. Record the actions separately and
do not close a migration gate on the sibling token.

### MIG-CLEAN-001 — Recoverable cleanup

Resolve exact paths and ownership before a move or delete. Preserve unique
content in the canonical history or a recoverable archive. For a tracked
project copy, update its pointer and verify behavior before removing the old
pack. Do not follow links or recursively delete a broad workspace target.
Record what was removed and how to recover it.

Before deleting a local repository or workspace after backup, verify commit
reachability and repository visibility against the live hosting API rather than
local tracking refs or stale docs, inventory gitignored non-reproducible user
data, credentials, and sibling or detached worktrees inside clean trees, keep
secrets off-remote in a private local vault and checksum-verify oversized
non-reproducible assets at a director-authorized archive destination, and
confirm exact remote SHAs and archive digests prior to deletion.

Before declaring project adoption complete, inspect every consumer of the
retired pack—not only `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`: CI jobs, build/generator scripts, manifests,
format exclusions, active verification commands, product UI routes, agent
hooks, and tool-provided onboarding responses can keep an old copy operational.
Pin a verified canonical source snapshot in reproducible CI, update those
consumers, and run the read-only `tools/check-adoption.py` audit. Where a
consumer emits instructions to an agent, inspect the actual response from its
installed entry point as well as its source and tests. A rebuilt file does not
replace an already-running process; restart and re-probe it before claiming
the live route migrated. If restart is unavailable, report live acceptance as
open. Resolve audit findings or explicitly retain and label historical
evidence before deleting a vendored tree.
For an ignored or standalone project directory without its own Git root, use
the checker's explicit `--filesystem` mode on that exact directory; a scan of
the parent Git repository does not establish the child project's status.
Treat excluded dependency caches, linked paths, nested repositories, and scan
limits as coverage boundaries, not proof of absence.

## Delivery and release

### OPS-DEL-001 — Complete package

Deliver complete files or an apply-ready package. Check for broken links,
missing imports, unmanaged prerequisites, and temporary residue.

### OPS-DEL-002 — Full replacements when useful

Prefer complete file replacements in human copy/paste handoffs. Tool-driven
patches are acceptable when the final tree is complete and reviewable.

A displayed excerpt is not a complete replacement file. Never write an
excerpt, ellipsis or a comment claiming the remainder is unchanged over an
existing source file. For a narrow in-place correction, patch the complete
workspace file and inspect the full diff before staging. Reconcile any
unexpected deletion against the approved baseline, including definitions
and tests outside the edited region. An intentionally authorized deletion
remains valid; an omitted remainder is incomplete even if the requested
lines appear correct.

### REL-PACKAGE-001 — Release contents

When a release is requested, include version, changelog, build command,
artifact, checksum or signature, installation/upgrade instructions,
compatibility, rollback, and known limitations.

### REL-DETERM-001 — Reproducible artifacts

Record source SHA and environment. Compare output hashes across clean builds
when deterministic release artifacts are claimed. A checksum of one build
proves identity of that artifact, not reproducibility.

Content-addressed package and artifact hashes MUST digest raw lossless byte
sequences using unambiguous length-prefixed framing with explicit schema or
domain separation. Lossy normalization before hashing—such as stripping line
endings, re-encoding arbitrary binaries as text, or collapsing unframed
delimiters—is forbidden because distinct payloads collide to identical digests.
Test suites for content-addressed trees MUST include newline, CR/LF, binary-byte,
and delimiter-collision negative controls.

### REL-UPGRADE-001 — Upgrade path

Document data and configuration migration, breaking changes, downgrade
limits, and backup/rollback. Test retained state when updating in place.

### REL-HARDEN-001 — Pre-ship evidence

Resolve critical security and quality findings. Source QA, release
packaging, deployment, live runtime, and physical acceptance have separate
gates and must be reported separately.

A human approval of terms, scope or an adaptation is its own evidence class.
Record the approver, the time and the source of that decision. Do not invent
a trial, demo or live-consumer observation to satisfy a gate, and do not treat
the approval record as that observation. Do not treat an observed trial,
demo or live-consumer result as the human approval. A checker that lets one
class close the other is wrong.

A new or changed release workflow needs at least one successful
non-publishing dry run before the change that adds it merges. A release or
deploy counts as proven only when the published remote object exists and the
hash of an independently downloaded copy matches the built artifact. A
token-permission readout or a pre-upload checksum is not that proof.

## Project lifecycle

### LIFE-PHASE-001 — Respect maturity

An explicitly scoped spike is not production. Growth requires stable
contracts and tests; maintenance protects compatibility; archive/deprecation
requires a clear stop-use marker and recovery path.

### LIFE-NODEAD-001 — No abandoned half-state

Keep active projects healthy, or archive them cleanly. Report a blocked
project honestly rather than calling partial QA complete.
Apply `CONST-RESOURCEFUL-001` before declaring a technical block; its core
definition requires engineered alternatives and evidence, not automatic deferral.

### LIFE-TOOL-001 — Developer setup

Prefer free, open, offline-capable and reproducible tools when feasible.
Document setup and verification so a fresh maintainer can reproduce the
development environment.
For a critical cloud or shared-service dependency, name an outage fallback:
the last verified local source, a recoverable work checkpoint, a manual
verification path, or an explicit pause. Budget API quotas, rate limits, and
time for the next safe checkpoint before starting a long destructive or
cross-repository operation. Never label an interrupted check as passed.
