# Constitutional evolution and single source of truth

**Version:** 7.13.0

**Authority:** `AGENTS.md`
**Canonical repository:** `MrWizard94-Compile/Agents-Constitution`

## GOV-SSOT-001 — One editable source

The accepted `main` branch of the canonical GitHub repository owns the
skill, law, process, templates, and verification tools. Each accepted commit
is a complete, immutable source snapshot. Generated installs, project
pointers, caches, local clones, tags, and archives may distribute or refer
to that snapshot; they do not acquire authority by being nearby.

## GOV-FREEZE-001 — A frozen invocation

At a top-level skill call, resolve and record a full commit SHA of accepted
`main`. Validate it. That revision governs the entire call. An amendment
authored during the call does not change its own gate or authorize itself.
The change becomes eligible only on a later call after acceptance on
`main`. If GitHub is unavailable, a previously verified mirror may be
used with a visible degraded-sync note.

Binding text MUST be read **byte-exact** from the frozen revision: a Git
checkout of that SHA confirmed with `tools/check-frozen-load.py --sha <SHA>`,
or a hash-verified `distribution/sync.py` snapshot. Where a consumer pins an
immutable historical commit in a local Git clone whose `HEAD` has moved on
without creating a temporary detached worktree, `tools/check-frozen-load.py --sha <SHA> --from-git`
verifies that exact commit object and all `SOURCE.json` `mirror_files` blobs
directly from Git objects (and callers must then read binding files from that
verified `<SHA>` object, not the moved worktree). Web-page converters,
search snippets, and other summarizing or model-relayed readers can help
resolve the SHA or locate a file, but their output is orientation, not law:
it may paraphrase or truncate without any visible sign. If only such a reader
is available, the handoff reports binding law as unverified and any completion
claim as partial. If the running loader's `skill-version` differs from the
frozen `SOURCE.json`, the frozen `SKILL.md` governs the call, the loader's
differing steps are not followed, and the handoff names both versions;
`--loader <running SKILL.md>` reports the drift.

## GOV-EVOLVE-001 — One meaningful improvement per call

Every top-level use of the `wpai-constitution` skill MUST author one
coherent, meaningfully useful Constitution change. Related file edits form
one change; unrelated changes do not become a bundle merely to meet a
count. The evolution step does not recursively create another obligation.

A qualifying change must reduce an identified future failure, ambiguity,
inefficiency, validation weakness, security risk, or quality gap. The agent
must state the observed problem, exact changed behavior, and a test or
review oracle that could show the improvement was wrong. Version bumps,
timestamps, ledger-only entries, changelog-only entries, renames without
semantic effect, duplicate rules, and cosmetic formatting do not qualify.

The standing requirement to evolve does not expand authorization for an
unrelated user task. If publication or canonical write is unavailable,
produce a complete, validated apply-ready patch or PR and mark the
evolution **staged, not propagated**. Do not claim the canonical
Constitution changed. A task-specific read-only instruction still controls
that task.

## GOV-RATCHET-001 — Safety and quality

An improvement must preserve or strengthen safety, human authority,
correctness, security, completeness, evidence truthfulness, and protected
rules. First look for an existing canonical rule and edit it there; avoid
adding a second home or a narrow rule for a one-off incident. Generalize
only from evidence, and use risk-proportional wording.

## GOV-CHANGE-001 — Review and acceptance

The canonical repository has one review slot: `main` plus, while needed,
`staging`. Inventory that slot before starting. Serialize
edits on the review branch with one integrator; never overwrite another
writer's work. If it is occupied, prepare a complete proposal patch with its
base SHA and evidence instead of creating another branch. The per-call
evolution obligation does not authorize branch proliferation. An artifact
queued for review remains **staged, not propagated** as law.

The repository's branch-creation ruleset permits only these two names, and
automatic head-branch deletion is enabled. Audit the live controls with
`python tools/check-branch-policy.py`; main's PR/CI protections remain separate.
After acceptance, retire the review branch under `VCS-CLEAN-001`. A future
change may recreate that same slot from then-current accepted `main`.
Changing the budget or allowed names requires director authorization.

1. Branch from the latest accepted `main` and check its current SHA.
2. Write one coherent change and update the version, changelog, ledger,
   registry, and migration notes only where needed.
3. Run `python -m unittest discover -s tests -v` and
   `python tools/validate-source.py`; test the new behavior directly.
4. Inspect the full diff for secrets, private data, broken links,
   conflicting rules, and unrelated changes.
5. Commit and push the reviewed amendment on staging. Verify its exact remote SHA and tree. Open a transient staging-to-main integration PR only for the required pre-integration gate.
6. A protected-invariant, authority, public exposure, or major
   architectural change requires explicit Human Director review before
   merge. Routine skill, tool, or non-protected law improvements merge
   under existing authorization once required status checks pass: do not
   leave an eligible green review-slot PR open across closeout, because
   an unmerged PR blocks `staging` for later calls.
   Obtain any required Director decision in conversation before opening the PR. If integration is blocked, close it and preserve the exact proposal on staging or in an approved recovery artifact. Verify zero open PRs at successful closeout.
7. Merge with a merge commit (`--merge`), confirm `staging`
   retirement and accepted `main` status checks via the hosting API, then
   sync generated mirrors from that accepted `main` SHA.

Do not race direct writes to `main`, force-push accepted history, silently
rewrite a release tag, or merge while a required check is red. If `main`
moves, reconcile the branch and rerun validation.

### Standing Director delegation for this repository

Recorded 2026-12-09. The Human Director (repository owner `MrWizard94-Compile`)
said he "will very rarely review it" and that "Keeper needs to manage it
solo". At 11:51 AM America/New_York on 2026-12-09 he answered "YES." in
conversation with Keeper to recording this delegation. The approval came
from the Human Director; Keeper did not grant it to itself.

Keeper, the WPAI Constitution steward agent, is the single maintainer and
integrator of this repository's review slot. Keeper may review, merge,
version (`VERSION`, `CHANGELOG.md`, `evolution/LEDGER.md`), tag and
release a change that weakens nothing: it preserves or strengthens safety,
security, protected rules, human authority, correctness, completeness and
evidence truthfulness under `GOV-RATCHET-001`. For such a change in this
repository, this record is the standing Director approval that `SOP.md`
Stage 9 requires for release.

A change that loosens safety, security, a protected rule, the Human
Director's authority, or the scope of this delegation still needs the
Director's explicit yes in conversation before merge. Step 6 above is
unchanged. This delegation does not approve spending, destructive actions,
secrets, confidential disclosures, deployment, external communications or
any other repository.

Recheck trigger: the delegation ends or narrows when the Human Director
revokes or changes it. Record any change of scope here in the same
reviewed change, with the Director's words and date.

## GOV-MIRROR-001 — Distribution

A mirror records canonical repository, source SHA, version, and a manifest
of generated files. Sync downloads all files from one resolved SHA, preflights
every target, replaces individual files atomically, and validates before
declaring success. A batch undo journal permits rollback after a failed or
interrupted install; it does not make the multi-file view instantaneous to
concurrent readers. Process-owned locks on every target prevent overlapping
installer batches from treating an active journal as an interruption. They do
not lock out arbitrary readers or third-party writers. Prune only previously
identified generated files.
Preserve local user data and unknown files.
The old `agents-constitution` install is a compatibility entry only until
the new skill is installed and verified; retire it through a recorded,
recoverable migration.

Manifest self-consistency alone does not prove canonical equivalence: use
`distribution/sync.py --verify-only --ref <SHA>` to verify read-only that
each installed mirror matches the exact canonical source commit, version,
required file inventory, and canonical blob digests with no unfinished
installer journals.

## GOV-ARCHIVE-001 — Historical sources

The source inventory identifies SOUL, SOUL v2, modular AGENTS Constitution,
skill revisions, project variants, and open proposals by path, hash, and
disposition. Preserve unique meaning in active law. Keep public history
free of private project data; record a checksum and private location
instead of publishing private content. Historical text is not active law.

Record each reviewed proposal's provenance, explicit disposition, rationale
and current canonical home. Distinguish pending, incorporated, already covered,
superseded, obsolete and rejected work; a rejection names the rule that
excludes it. Preserve original patch hashes when archiving;
moving a file or closing a PR alone is not evidence of review or acceptance.
Validate the proposal register before reporting an empty unresolved queue.

## Versioning

The pack and skill share one SemVer `VERSION`. The `**Version:**` header
of `AGENTS.md`, `SOP.md` and `governance/EVOLUTION.md` states that same
pack version; there are no separate document versions. A major release
changes a binding contract or migration path; a minor release adds
compatible capability; a patch fixes behavior without weakening the contract. Git tags
are immutable. The ledger records why a change matters, but the actual
substantive diff is the evidence of evolution.
