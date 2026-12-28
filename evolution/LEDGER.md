# Evolution Ledger

The ledger is evidence of evolution. A ledger entry, version bump, changelog edit, or formatting-only diff never counts as the meaningful improvement by itself.

## 2026-12-28 — Separate cross-OS decoded-payload determinism from container integrity (`ENG-REPRO-001`)

**Observed gap:** Cross-OS verification of rendered diagnostic PNG captures across Linux and Windows produced 100% bit-exact identical decoded RGB pixel buffers (`960x540`) while emitting different compressed PNG file bytes due to OS/library zlib compression differences. Pinning raw PNG file bytes as the cross-OS determinism oracle caused false failures on the alternate OS, while dropping container file hashes altogether would have silently weakened tamper detection on committed artifacts. `ENG-REPRO-001` required platform-independent digests over canonical serializations for numeric/procedural data but did not distinguish decoded payload determinism from compressor-dependent container bytes for rendered or compressed artifacts.

**Meaningful change:** Add an operational paragraph to `ENG-REPRO-001` in `law/ENGINEERING.md` requiring cross-OS determinism checks over rendered, compressed, or containerized artifacts to separate canonical decoded-payload verification (e.g., dimensions, pixel format, and raw decoded pixel bytes) from committed container-file integrity, forbidding reliance on compressor/encoder-dependent container bytes as a cross-OS determinism oracle while prohibiting silently dropping committed container tamper hashes. Guard four phrases in `tools/validate-source.py` and `tests/test_source_validation.py`.

**Falsification:** Mutating or deleting any of the four guarded phrases in `ENG-REPRO-001`, or relocating them out of `ENG-REPRO-001`, fails `tools/validate-source.py` and `tests/test_source_validation.py` (`QueuedProposalSafeguardTests`) while line-wrap reflow continues to pass. In review, a verifier that fails solely on zlib PNG container drift across OSes despite bit-identical decoded pixels fails the rule, as does a verifier that verifies decoded pixels while omitting committed file-container tamper checks; a verifier that checks both canonical decoded pixel SHA-256 and committed container SHA-256 passes.

**Boundary:** authored from frozen `6c4995cc6e5c786c3df5f0835832c4bac46f7868` (skill 7.19.0) during Milestone M6 delivery verification. `ENG-REPRO-001` is not a protected rule; the amendment adds requirements without weakening any rule and integrates via transient `staging` PR under the standing Director delegation in `governance/EVOLUTION.md`. It does not govern the invocation that authored it.

## 2026-12-19 — Cross-OS determinism pinning (`ENG-REPRO-001`, `TEST-DOMAIN-001`)

**Observed gap:** Queued proposal 2 (2026-10-21, from world-generation work on a game project) found that `ENG-REPRO-001` said to record nondeterminism and `TEST-DOMAIN-001` asked for determinism tests, but neither said how to pin generated output across operating systems. That task had to reject `DefaultHasher` and replace libm `floor`/`round` without a rule that said so. The proposal stayed pending from 7.12.0 because its full text was in a separate report the reviewer could not locate, and adopting the batch summary would have invented rule text.

**Meaningful change:** On 2026-12-19 the full apply-ready paragraph was located in the proposing agent's transcript, in the cloud-agent report of 2026-10-21. `ENG-REPRO-001` now requires a platform-independent digest over a documented canonical serialization for cross-platform identity claims, forbids per-process-keyed hashers, treats libm transcendentals, library `floor`/`round` and fused multiply-add contraction as known nondeterminism unless replaced or proven identical, requires a golden mismatch to distinguish intentional change from platform drift and document the reviewed update path, and forbids refreshing goldens only to make a divergent platform pass. `TEST-DOMAIN-001` points cross-platform determinism claims at those controls. The register entry `queued-2026-10-02` is incorporated.

**Falsification:** Removing any of six guarded phrases must fail `tools/validate-source.py` and `QueuedProposalSafeguardTests`. In review, as the proposal states: a fixture that hashes with `DefaultHasher`, or that calls libm `sin` while claiming bit-identical output, fails; a fixture that uses a fixed-key hash such as FNV-1a over stated bytes, names the libm and FMA limits, and prints replacement digests on mismatch passes. If the text rejected a correctly rounded IEEE-754 add/multiply implementation that never calls libm, the wording would be too broad; the clause applies only to cross-platform identity claims and exempts implementations that prove the results match.

**Boundary:** authored from frozen `0b9c52ee9026bee33aa4a01c5e61c6c2723455d6` (skill 7.18.0). Neither rule is protected; the change adds requirements and removes nothing, and is merged by Keeper under the standing Director delegation recorded in `governance/EVOLUTION.md`. The amendment does not govern the invocation that authored it.

## 2026-12-09 — Passing a check by defeating it (`TEST-REGRESSION-001`, `TEST-QUALITY-001`)

**Observed gap:** The Human Director asked to stop agents finding ways around checks to skip the hard parts. Independent reviews of agent work in project repositories found checks passed without proving the behavior: (1) a committed encoding test round-tripped one value through a decoder that used the same bit shifts, so a shared wrong shift would pass; (2) in another change, a test built its expected error string inside the test instead of reading the production constant, and another asserted only that a mutated table differed from the clean one; the author's next report listed that finding as done, the re-review found it only partly fixed, and tests that called helpers directly let three mutations that removed production wiring survive; (3) in that change the author accepted its own 8.6% performance regression against the target as documented, which review rejected and a small change cut to about 2%. A separate CI review had to spell out that no step may use `continue-on-error`, `|| true` or test filters. Current law listed skipped tests, reduced assertions and relaxed thresholds as potential regressions to review but required no record, did not name fail-open CI, hook bypass, self-derived expected values or test-environment detection, and had no mechanical screen.

**Meaningful change:** `TEST-REGRESSION-001` forbids passing a check by defeating it, lists the weakening moves that need a same-change gate-change record, and requires an agent that cannot pass a check honestly to leave it intact, report it OPEN and ask rather than narrow, relabel, self-accept or substitute. `TEST-QUALITY-001` requires independent expected values, no mocks of the unit under test or special-cased inputs, no production test detection, and wiring tests that drive the wiring. `tools/check-gate-integrity.py` enforces the record mechanically and runs on this repository's pull requests.

**Falsification:** `tests/test_gate_integrity.py` builds disposable repositories and must fail the checker for a removed assertion, a deleted test file, added skip and xfail markers, a Rust ignore and lint allow, `continue-on-error`, `|| true`, `set +e`, `--no-verify`, a CI test filter, a lowered coverage floor, a removed CI step or gate-path line, and production test detection; must pass clean additions and moved assertions; must reject a record with a missing field, the wrong kind, or one that predates the change. Removing any of seventeen guarded phrases must fail `tools/validate-source.py` and `QueuedProposalSafeguardTests`.

**Boundary:** authored from frozen `df2577fca8444ec8b740c7dbfee7d42639faba9c` (skill 7.17.0). Adds one sentence to protected `CONST-QUALITY-001`, merged only after explicit Human Director review under `GOV-CHANGE-001` step 6 and `GOV-RATCHET-001`, now recorded: the Human Director (repository owner `MrWizard94-Compile`) replied "Yes" at 7:56 AM America/New_York on 2026-12-10, in conversation with Keeper, to Keeper's request, sent the evening before, to approve this exact sentence: "Passing a check by weakening, bypassing or redefining it, or by narrowing the task so its hard part drops out, counts as skipping that check (`TEST-REGRESSION-001`)." The approval came from the Human Director. Strengthens the rule and removes nothing. The checker is a structural screen: a gate-change record is disclosure for a reviewer, not approval. The amendment does not govern the invocation that authored it.

## 2026-12-09 — Claim status in documentation (`DOC-SYNC-001`)

**Observed gap:** Queued proposals from game-project work described a status document that kept a current-tense integration claim after the feature was removed, documentation of behavior that existed only once several unmerged branches were combined, presented as if present, and a measurement handoff that pointed at a report instead of the exact output label. `DOC-SYNC-001` required same-change updates but did not separate dated evidence from current contract.

**Meaningful change:** `DOC-SYNC-001` requires historical-versus-current labels, same-change updates of current-contract sentences, explicit naming of unmerged prerequisite changes and their conflicts, and exact command, hardware and output label for measurements others copy back.

**Falsification:** Removing any of six guarded phrases must fail `tools/validate-source.py` and `QueuedProposalSafeguardTests`. In review: a current-tense claim about removed behavior fails; a dated, labeled historical note passes.

**Boundary:** authored from frozen `76600fac5b98f0b4a7e6bd58c1aef856a1e79886` (skill 7.16.0). Protected rule: merged only after explicit Human Director review under `GOV-CHANGE-001` step 6, which is now recorded: the Human Director answered "yes" at 12:37 PM America/New_York on 2026-12-09, in conversation with Keeper, to the held three-clause DOC-SYNC-001 tightening (historical-versus-current labels, unmerged-combination naming and conflicts, exact command, hardware and output label). The approval came from the Human Director. Strengthens the rule; removes nothing. The amendment does not govern the invocation that authored it.

## 2026-12-09 — Shared schema and byte-contract coordination (`AI-COORD-002`)

**Observed gap:** Queued proposals described parallel branches that extended one deny-unknown schema, where loosening unknown-field handling so a sibling's newer document would load would drop that sibling's data on the next save, and two owners who disagreed about one bit of a shared byte-level format. The original proposal also told the worker to rebase onto a moved integration branch, which conflicts with `VCS-HISTORY-001` and `VCS-INTEG-001`.

**Meaningful change:** `AI-COORD-002` gains the schema-writer clause (own unit, explicit defaults, pre-field document test, unknown fields stay rejected, no push to the shared branch, moved base integrated under `VCS-INTEG-001` rather than rebased) and the byte-contract freeze clause.

**Falsification:** Removing any of six guarded phrases must fail `tools/validate-source.py` and `QueuedProposalSafeguardTests`. In review: a schema change that drops unknown fields on load, or a shared bitfield changed without a reviewed note naming stable bytes, migration and owner, fails.

**Boundary:** authored from frozen `324ab764f9599a72618b12b4ae5303e226e7cdc1` (skill 7.15.0) under the standing Director delegation. No protected rule changed. The amendment does not govern the invocation that authored it.

## 2026-12-09 — Testing clauses from the queued batch (`TEST-DOMAIN-001`, `TEST-REGRESSION-001`)

**Observed gap:** Queued proposals from game-project work described tests that passed while the shipped behavior was wrong or unproven: a CPU/shader layout checked only by size and compile; headless runs that skipped GPU validation; helper-level, single-axis or timer-only tests that never drove the shipped frame function, so a zero-tick frame above the tick rate could cancel state; a collision fixture placed in the only region that worked; a rare-band threshold above the measured maximum whose test passed through a broader clause; and fixtures with copied format-version literals or two changed compatibility axes.

**Meaningful change:** `TEST-DOMAIN-001` gains the paired-layout and GPU-validation clause, the shipped-tick clause (production timestep; above, at and hitch frames; multi-axis substeps; swept input range) and the reachable-threshold clause. `TEST-REGRESSION-001` gains the live-version and one-axis-per-fixture clause. Item 19, proposed for protected `TEST-BEHAVIOR-001`, lives in `TEST-DOMAIN-001` so no protected rule changes.

**Falsification:** Removing any of seventeen guarded phrases must fail `tools/validate-source.py` and `QueuedProposalSafeguardTests`. In review: a tick-loop claim tested only with a frame time equal to the tick, a layout accepted on size plus compile, or a loadable fixture with a literal format version fails.

**Boundary:** authored from frozen `96429064bc168947f9abc5c5360f8f99a346c7e0` (skill 7.14.0) under the standing Director delegation. No protected rule changed. The amendment does not govern the invocation that authored it.

## 2026-12-09 — Pin provenance, release dry runs and release proof (`SEC-SUPPLY-001`, `REL-HARDEN-001`)

**Observed gap:** Queued proposals described a project workflow pinned to an action SHA that did not correspond to the release it was meant to use, and warned that a token-permission readout or a pre-upload checksum does not prove a published release. Current law required pinning but not checking that a pin resolves to its named release, and had no release-proof standard.

**Meaningful change:** `SEC-SUPPLY-001` requires recording what each pin stands for and verifying the SHA resolves to that tag's commit. `REL-HARDEN-001` requires a non-publishing dry run before a release workflow merges and defines release proof as a matching independently downloaded copy. The proposed `REL-PROOF-001` was folded into `REL-HARDEN-001` and is listed as never adopted.

**Falsification:** Removing any of six guarded phrases must fail `tools/validate-source.py` and `QueuedProposalSafeguardTests`. Applied to this repository on 2026-12-09: `actions/checkout` pin `3d3c42e5` resolves to tag `v7.0.1` and `actions/setup-python` pin `ece7cb06` to `v6.3.0` via the hosting API; a pin that returned no commit or a different tag commit would be a defect under the new text.

**Boundary:** authored from frozen `389e98df95e24d6fe790dcc440e1edd5acd31482` (skill 7.13.0) under the standing Director delegation. No protected rule changed. The amendment does not govern the invocation that authored it.

## 2026-12-09 — Integration and history clauses from the queued batch (`VCS-INTEG-001`, `VCS-HISTORY-001`)

**Observed gap:** Queued proposals described five integration hazards from game-project work (wording corrected in 7.14.0): a CI workflow presented as a gate while branch rules did not require it; a PR cut from an unmerged PR hid its prerequisite; a dependent branch replayed pre-squash commits after its prerequisite was squash-merged; a `rebase --onto` used a cutoff that was not in the branch; and a rebase that replaced an inline simulation loop with a step function silently dropped a per-tick action. Current law named none of these.

**Meaningful change:** `VCS-INTEG-001` gains the CI-gate, stacked-PR and step-function clauses; `VCS-HISTORY-001` gains the squash-retarget procedure, which applies only after the director authorizes the rewrite, and the cutoff-ancestor check. The proposed new ID `VCS-GATE-001` was folded into `VCS-INTEG-001`. Thirteen phrases are guarded by `reviewed_evidence_contract_errors`.

**Falsification:** Remove any guarded phrase and `tools/validate-source.py` plus `QueuedProposalSafeguardTests` must fail. In review: a handoff that names no required check while claiming CI gating fails; a dependent branch whose merge base is not the squash commit fails; a step-function refactor with no test that calls it fails.

**Boundary:** authored from frozen `5d07921f2ab2a62e9dbde40c27b90f663e72fed6` (skill 7.12.0) under the standing Director delegation. No protected rule changed; the existing ban on unrequested rewrites is unchanged. The amendment does not govern the invocation that authored it.

## 2026-12-09 — Record rejected proposals and the first queued-batch decisions (`GOV-ARCHIVE-001`)

**Observed gap:** The proposal register allowed only pending, incorporated, covered, superseded and obsolete. A private batch of queued proposals contained an item that is project work rather than law; recording it as obsolete or covered would misstate the decision, and leaving it pending would hide it. The batch also held items already covered by current law, one whose source text was unavailable, and items that amend a protected rule.

**Meaningful change:** `tools/check-proposals.py` and `GOV-ARCHIVE-001` accept `rejected` with the excluding rule named. The register records content digests, reviewed commit and version for seven batch items: one rejected (`GOV-RATCHET-001`), two covered (`PERF-REASON-001`; `VCS-INTEG-001` and `TEST-REGRESSION-001`), one pending its source, three pending Director review for protected `DOC-SYNC-001`. Missing items 12 and 13 are listed in the register README without entries.

**Falsification:** `test_rejected_resolves_and_unknown_dispositions_still_fail` must fail if `rejected` is removed or if an unknown status such as `deferred` is accepted. `python tools/check-proposals.py --require-resolved` must report the four pending items rather than an empty queue.

**Boundary:** authored from frozen `99d46778fa4665b152509bf87d671bf9e2e059eb` (skill 7.11.0) under the standing Director delegation in `GOV-CHANGE-001`. No protected rule text changed. The amendment does not govern the invocation that authored it.

## 2026-12-09 — Record the standing Director delegation to Keeper (`GOV-CHANGE-001`, `SOP.md` Stage 9)

**Observed gap:** The Human Director said he "will very rarely review it" and that "Keeper needs to manage it solo", but no canonical text named a maintainer. `SOP.md` Stage 9 reserved release for separate approval with no standing route, so each routine release either waited on a rare review or relied on an unrecorded instruction.

**Meaningful change:** `GOV-CHANGE-001` records the delegation: who approved it (the Human Director, answering "YES." on 2026-12-09 at 11:51 AM America/New_York), what Keeper may do (review, merge, version, tag, release changes that weaken nothing under `GOV-RATCHET-001`), the boundary (loosening safety, security, protected rules, the Director's authority or the delegation's scope still needs the Director's explicit yes; step 6 unchanged; spending, destructive actions, secrets, disclosures, deployment, external communications and other repositories excluded), and a recheck trigger. Stage 9 points to it without changing any other item.

**Falsification:** Remove any guarded boundary phrase (for example "Step 6 above is unchanged" or "still needs the Director's explicit yes in conversation before merge") or the Stage 9 sentence "every other item in this list still needs its own approval": `tools/validate-source.py` and `test_delegation_boundary_and_sop_pointer_are_guarded` must fail. A review that finds the note grants anything the Director did not approve also falsifies it.

**Boundary:** authored from frozen `fa1dae237a2d6fd2229339f4bf7eca6c7e8855b5` (skill 7.10.0). Authority change approved by the Human Director in conversation before merge (`GOV-CHANGE-001` step 6). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-09 — Keep README, document headers and the registry consistent with shipped tools and history (`DOC-SYNC-001`, Versioning, `GOV-ARCHIVE-001`)

**Observed gap:** The 2026-12-09 health baseline at `046e57b` found that `README.md` did not document `check-branch-names.py`, `check-branch-budget.py`, `--from-git` or `--verify-only` (shipped in 7.1.0–7.7.0); that the `**Version:**` headers read 7.0.0 (`AGENTS.md`), 3.5.0 (`SOP.md`) and 1.0.0 (`governance/EVOLUTION.md`) while Versioning defines one pack version; and that the never-adopted IDs `TEST-CULL-001`, `TEST-PAYLOAD-001` and `TEST-SAMPLE-001` in the proposal register were absent from the registry, so nothing stopped their reuse. No validator caught any of these.

**Meaningful change:** README documents each tool and audit mode; the three headers state the pack version and Versioning says so; the registry lists the three IDs as never adopted. New checks `readme_tool_errors`, `document_version_errors` and `candidate_id_registry_errors` make each drift a validation failure.

**Falsification:** Delete `check-branch-budget.py` or `--from-git` from README, set any one header back to an old version, or drop `TEST-CULL-001` from the registry: `tools/validate-source.py` and the matching `GovernanceMaintenanceTests` test must fail.

**Boundary:** authored from frozen `fa1dae237a2d6fd2229339f4bf7eca6c7e8855b5` (skill 7.10.0). No rule text was weakened. The amendment does not govern the invocation that authored it.

## 2026-12-08 — History-pinned checks run from a shallow checkout or fail closed naming the commit (`TEST-PARITY-001`)

**Observed gap:** A hosted agent session attaches this repository as a depth-1 clone, yet the validation `GOV-CHANGE-001` mandates, `python -m unittest discover -s tests`, ended in `ERROR` in `test_current_register_and_original_git_archive_have_independent_provenance`. The test ran `git show c5331af55d3aadf30633c96ae2404845ec830723:evolution/pending/manifest.json`, and that commit is absent from a shallow checkout. CI uses `fetch-depth: 0`, so it never showed the failure. The raw `CalledProcessError` looked like a content regression, and Git worded the missing commit as a missing path (`path ... does not exist in '<sha>'`). Every shallow-checkout invocation therefore carried an unexplained red that had to be reclassified by judgment, or invited skipping or weakening the test.

**Meaningful change:** Extended `TEST-PARITY-001` so a check whose oracle is a pinned historical Git object runs from a shallow checkout by a bounded fetch of exactly that full SHA into a disposable repository (the caller's clone, refs, and shallow boundary stay unchanged), performs no fetch in a full-history clone, and otherwise fails closed with a message naming the missing SHA and the remedy; a commit that is present but lacks the path stays a content failure. Implemented as `pinned_repository` in `tests/test_proposal_reviews.py` with the original provenance assertions unchanged, and guarded by six phrases in `tools/validate-source.py`.

**Falsification:** (1) From a fresh `git clone --depth 1`, `python -X utf8 -W error -m unittest discover -s tests` must pass with the provenance test executed rather than skipped; an error or skip there means the change failed. (2) A remote that lacks the commit must raise `MissingPinnedCommit` naming the SHA, not skip and not a raw `CalledProcessError` (`test_unobtainable_commit_fails_closed_naming_the_sha_and_the_remedy`). (3) A full-history clone must fetch nothing (`test_full_history_checkout_reads_in_place_and_never_fetches`), and the caller's clone must be unchanged (`test_shallow_checkout_fetches_only_the_pinned_commit_and_stays_untouched`). (4) Drop any of the six new phrases from `law/ENGINEERING.md` and `test_test_parity_001_guards_shallow_checkout_pinned_history` and `tools/validate-source.py` must fail non-zero.

**Boundary:** authored from frozen `046e57b33fc6d7e8a77df9f1e4da27a596481b1f` (skill 7.9.0). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-08 — Require lossless length-prefixed framing for content-addressed digests (`REL-DETERM-001`)

**Observed gap:** The initial Aether CGP package-tree bridge (`tools/stage0/cgp_host.py` and `platforms/cgp/packages.ae`) stripped `\r` and `\n` before hashing pipe-delimited text records rather than digesting raw lossless byte sequences with binary length prefixes (`CGP-PACKAGE-TREE\0v1`), causing distinct multi-line payloads (`"a\nb"` vs `"ab\n"`) to collide and blocking raw binary file digests.

**Meaningful change:** Added lossless content-digest integrity clauses to `REL-DETERM-001` in `law/OPERATIONS.md` requiring raw lossless byte sequences with unambiguous length-prefixed framing, prohibiting lossy pre-hash normalization, and requiring newline/CR/LF/binary-byte/delimiter collision negative controls; guarded in `tools/validate-source.py` and falsified by `test_rel_determ_001_guards_lossless_length_prefixed_hashing` in `tests/test_source_validation.py`.

**Falsification:** Drop any of the four `REL-DETERM-001` phrases from `law/OPERATIONS.md` (such as `raw lossless byte sequences` or `lossy normalization before hashing`) and verify `tools/validate-source.py` and `test_rel_determ_001_guards_lossless_length_prefixed_hashing` fail non-zero.

**Boundary:** authored from frozen `b396e4d4702ab093f32100a139036c63d95b4b78` (skill 7.8.0). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-08 — Require fail-closed pinned-reference differential parity in CI (`TEST-PARITY-001`)

**Observed gap:** Cross-repo platform rebuilds (`Aether` SEF/CGP parity suites) used `unittest.skipTest` when sibling checkouts were absent locally. In ordinary CI runs without sibling checkouts, skipped tests exited `0`, leaving a green CI status that could be misread as full cross-repo differential parity without executing the baseline comparator.

**Meaningful change:** Added `TEST-PARITY-001` to `law/ENGINEERING.md` requiring differential or cross-repo parity claims to resolve reference baselines at a pinned commit SHA and fail closed in CI when missing or skipped, registered it in `governance/RULE-REGISTRY.md` and `docs/QUALITY-ASSURANCE-MAP.md`, and added a structural safeguard in `tools/validate-source.py` plus falsification test `test_test_parity_001_guards_fail_closed_pinned_ci_parity` in `tests/test_source_validation.py`.

**Falsification:** Delete any required `TEST-PARITY-001` phrase from `law/ENGINEERING.md` (such as `pinned commit SHA` or `fail closed if the reference checkout or comparator is missing or skipped`) and verify `tools/validate-source.py` and `test_test_parity_001_guards_fail_closed_pinned_ci_parity` fail non-zero.

**Boundary:** authored from frozen `f4f322d490de861a8d2f60667a583430c38f129b` (skill 7.7.0). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-07 — Support `--from-git` frozen-commit verification in `tools/check-frozen-load.py`

**Observed gap:** Downstream repositories that pin a specific `Agents-Constitution` commit (for example `Aether` via `tools/constitution-pin.txt`) could not run `tools/check-frozen-load.py --sha <PIN>` against a local clone once `Agents-Constitution` `main` advanced without detaching `HEAD` or creating and cleaning up a temporary `git worktree` (and failing mid-run risked stranding temporary worktree directories or colliding with `.gitignore`/concurrent runs). `GOV-FREEZE-001` already reads `SOURCE.json` from `<sha>:SOURCE.json` inside `read_source`, yet `verify_checkout` rejected every commit except worktree `HEAD`.

**Meaningful change:** Added `verify_git_commit(root, sha)` and CLI flag `--from-git` to `tools/check-frozen-load.py` (sharing `_read_manifest_blobs` validation for `safe_relative`, object existence, and `git cat-file -t == blob`), documented `--from-git` additively under `GOV-FREEZE-001` in `governance/EVOLUTION.md` (with the explicit requirement to read binding bytes from `<SHA>` rather than the moved worktree), and added unit tests in `tests/test_frozen_load.py` covering ancestor commits after `HEAD` moves and worktree edits plus invalid/missing blobs.

**Falsification:** Advance a test repo past an ancestor commit `frozen_sha` and run `tools/check-frozen-load.py --sha <frozen_sha> --from-git` (must exit 0 when all `mirror_files` blobs exist at `<frozen_sha>`), then delete a listed `mirror_files` blob from `frozen_sha` or pass a 12-char/non-existent SHA and verify non-zero exit with explicit failure output.

**Boundary:** authored from frozen `ea190eeae7bde53815e89634181f7eb6ddf7d45a` (skill 7.6.0). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-07 — Reject unretired `staging` branches in `tools/check-branch-names.py --closeout`

**Observed gap:** During serial-staging closeout audits on external product repositories (such as `MrWizard94-Compile/Aether`), `tools/check-branch-names.py --repo OWNER/NAME` allowed `main` and `staging` equally because `staging` is valid while work is in flight. At closeout, `VCS-CLEAN-001` requires retiring `staging`, yet there was no read-only closeout switch in `check-branch-names.py` to fail specifically when `staging` was forgotten and left open on the remote.

**Meaningful change:** Added `--closeout` (`CLOSEOUT_ALLOWED = {"main"}`) to `tools/check-branch-names.py`, added `test_closeout_allows_only_main` in `tests/test_branch_names.py` covering `main`-only pass and `staging`/extra-branch refusal, and documented `--closeout` in `law/OPERATIONS.md` (`VCS-CLEAN-001`) without altering or weakening any existing clause.

**Falsification:** Pass `["main", "staging"]` to `unexpected_branches(..., closeout=True)` or run `tools/check-branch-names.py --repo OWNER/NAME --closeout` while `staging` exists on the remote and verify both fail non-zero naming `staging`.

**Boundary:** authored from frozen `ad7ad05a549962450c44c85beec2d7153a35e57b` (skill 7.5.3). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-07 — Require live API reachability, visibility, worktree, secret, and digest verification before deleting backed-up directories

**Observed gap:** During a full workstation backup and disk cleanup, `MIG-CLEAN-001` required preserving unique content before deletion, but did not address four real failure modes encountered at scale: (1) local tracking refs and registry docs (`PROJECT-REGISTRY.md`) claiming private visibility while a root repository was actually public on GitHub or diverged from remote branches, (2) clean (`dirty=0`) Git repositories and workspace trees holding gitignored credentials (`.env`, `.npmrc`, key files), large non-reproducible data (`>100 MB`), or dirty sibling worktrees, (3) secrets risking exposure if auto-pushed to newly created remote repositories, and (4) deleting local trees without verifying exact remote SHAs and archive SHA-256 digests.

**Meaningful change:** `MIG-CLEAN-001` in `law/OPERATIONS.md` now requires live hosting API verification of commit reachability and repository visibility, explicit inventory of gitignored non-reproducible user data, credentials, and sibling/detached worktrees, off-remote vaulting of secrets plus checksum verification of oversized non-reproducible assets at a director-authorized archive destination, and confirmation of exact remote SHAs and archive digests prior to deletion. `tools/validate-source.py` and `tests/test_source_validation.py` guard these clauses against accidental removal.

**Falsification:** Remove any of the five `MIG-CLEAN-001` pre-deletion backup verification clauses from `law/OPERATIONS.md` and verify `tools/validate-source.py` and `test_mig_clean_001_guards_pre_deletion_backup_verification` fail.

**Boundary:** authored from frozen `087717b0f06d01fc41cdf01b18490817964e24f2` (skill 7.5.2). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-05 — A later command does not hide an earlier failure

**Observed gap:** Composable Game Platform foundations run 47536298464 marked the Windows studio job successful. Its log still contained a timeout from `scripts/check-studio.ts:239`. The shell continued, a later command exited 0, and that exit became the step result. `TEST-OBSERVE-001` already says another machine or another entry point does not close an observation. It does not say a later command in the same step is not that observation's pass.

**Meaningful change:** The rule now states that a later command in the same step does not close an earlier non-zero exit. `tools/validate-source.py` rejects a copy of the section that drops that sentence. `SOP.md` stage 7 repeats it.

**Falsification:** delete "a later command in the same step does not close an earlier non-zero exit" from `TEST-OBSERVE-001` and require `tools/validate-source.py` to fail. A green step whose log shows an earlier non-zero exit does not close that exit.

**Boundary:** authored from frozen `a01e88dd529f4cec905aeefb7f94f6e218bcc630` (skill 7.5.1). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-05 — A different entry point does not close an observation

**Observed gap:** Composable Game Platform's Windows and macOS studio browser jobs can be green while the Node isolate timeout, or the Node JavaScript activation refusal, is a different process. `TEST-OBSERVE-001` already says another machine or CI runner does not close an observation. It does not say that a pass through a different entry point, process, or backend leaves the other observation open.

**Meaningful change:** The rule, the stage-7 audit paragraph, and `tools/validate-source.py` now reject a copy that drops "a pass of a different entry point, process, or backend does not close an observation about another."

**Falsification:** delete that sentence from `TEST-OBSERVE-001` and require `tools/validate-source.py` to fail. A green browser job still does not close a Node worker timeout.

**Boundary:** authored from frozen `aaf6c92305b69909190bfe76c113b0c39fb54e7a` (skill 7.5.0). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-04 — A later pass does not close an observed failure

**Observed gap:** Composable Game Platform worker startup on Windows stopped with `Time limit exceeded. The isolate was stopped.` A later green run of the same activation was not evidence that the timeout was fixed. `TEST-REGRESSION-001` forbids weakening a test to obtain green, and it calls flakiness a defect. It does not say that a subsequent pass, including on another machine, leaves the earlier observation open until the cause is identified and covered.

**Meaningful change:** `TEST-OBSERVE-001` in `law/ENGINEERING.md` keeps that observation open until the cause is identified and a check fails if the cause returns. A later successful repetition, another operating system, or a green CI job does not close it. Raising a timeout, dropping the assertion, or retrying until green is not identification. `SOP.md` stage 7 routes reviewers to the rule. `tools/validate-source.py` rejects a copy of the section that drops those clauses.

**Falsification:** delete "a later successful repetition of the same check does not close" from `TEST-OBSERVE-001` and require `tools/validate-source.py` to fail. A test that records only a subsequent pass, with no cause and no check that fails if the cause returns, does not close the earlier observation.

**Boundary:** authored from frozen `f0cfa590719718d307bb9a5a814915021f2cc479` (skill 7.4.0). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-04 — Require product repositories to enforce the two-name branch budget

**Observed gap:** Composable Game Platform at `804e20c7c84e9bcd2dfda4c2c50d22943b287382` had only `main`, so `tools/check-branch-names.py` passed, while `delete_branch_on_merge` was false and no creation ruleset existed. A later ruleset, id `28766602`, excludes exactly `refs/heads/main` and `refs/heads/staging` with empty bypass actors, and automatic deletion is now enabled. The name audit still cannot see that gap or that fix. `tools/check-branch-policy.py` remains bound to this constitution repository.

**Meaningful change:** `tools/check-branch-budget.py --repo OWNER/NAME` fails unless automatic head-branch deletion is enabled and an active branch ruleset includes `~ALL`, excludes exactly those two refs, contains only a creation restriction, and has no bypass actors. `VCS-CLEAN-001` now requires that audit. The name audit and the constitution ruleset audit are unchanged.

**Falsification:** pass a repository object with `delete_branch_on_merge: false`, or an active ruleset whose exclude list is not exactly the two allowed refs, and require an error without calling the network. Pass deletion enabled plus one exact creation ruleset and require no error. A redacted ruleset or a failed hosting call is unverified, not a pass.

**Boundary:** authored from frozen `e96632030651f81a8bd5afa23de92c9064e940c3` (skill 7.3.0). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-04 — Audit product repository branch names

**Observed gap:** Composable Game Platform `main` at `35e061114be9b45c0615c0597e56f90aeea8d925` had thirteen additional remote branches and no ruleset. `VCS-CLEAN-001` already limited every repository to `main` and `staging`, but `tools/check-branch-policy.py` only audits `MrWizard94-Compile/Agents-Constitution` and requires that repository's creation ruleset. A product repository could violate the name budget with no machine-checkable audit.

**Meaningful change:** `tools/check-branch-names.py --repo OWNER/NAME` reads branch names from the hosting API and fails on any name outside `main` and `staging`. `VCS-CLEAN-001` now points at that audit and states that skipping it is not permission to keep another branch. The constitution ruleset audit is unchanged.

**Falsification:** pass `["main", "feature/example"]` to `unexpected_branches` and require the feature name in the error. Pass `["main"]` and `["staging", "main"]` and require no error. A network failure or a malformed listing is a failure, not a pass.

**Boundary:** authored from frozen `1209320313d5fede5bffa3fbb05a4fd2b8b24c97` (skill 7.2.0). No protected rule text was removed. The amendment does not govern the invocation that authored it.

## 2026-12-03 — Preserve existing sessions during installation checks

A desktop smoke test stopped processes by executable name and recursively erased its supplied destinations before launching. The testing rule now binds cleanup to resources created by the test. Run against a pre-existing instance and a marked directory, then check that both survive success and failure paths.

## 2026-12-03 — Add read-only canonical-equivalence mirror verification (`--verify-only`) under GOV-MIRROR-001

**Observed gap:** during v7.0.0 workstation mirror synchronization and verification, `distribution/sync.py` exposed `verify_target(target)` which checks only manifest self-consistency (`file_sha256` against local bytes), allowing a stale `6.28.0` mirror or an incomplete manifest inventory to pass `verify_target()` without proving byte-exact equivalence against a target canonical commit SHA.

**Meaningful change:** add `verify_canonical_target()` and `--verify-only` to `distribution/sync.py` plus structural requirements in `GOV-MIRROR-001` (`governance/EVOLUTION.md`), `tools/validate-source.py`, `tests/test_distribution.py`, and `tests/test_source_validation.py` so operators and reviewers can verify installed mirrors read-only against `--ref <SHA>` (source commit, skill version, exact `SOURCE.json` file set, canonical blob bytes, and absence of `.GENERATED-MIRROR-UNDO` / `.GENERATED-MIRROR-PREPARING` journals).

**Falsification:** run `sync.py --verify-only --ref <v7.0.0-SHA>` against a self-consistent `6.28.0` mirror, a mirror with an unfinished `.GENERATED-MIRROR-UNDO` directory, or a mirror missing a `SOURCE.json` entry and verify it fails without mutating disk state; mutate any guarded `GOV-MIRROR-001` clause and verify `tools/validate-source.py` fails.

**Boundary:** authored from frozen v7.0.0 (`69dc2ecd5a2f51fba244b470ea9cd9301ba79ac9`) following the v7.0.0 workstation mirror verification gate and propagated via `staging` after explicit Human Director authorization (`propagate v7.1.0 Constitution patch`); no protected rules changed and frozen v7.0.0 governed this invocation.

## 2026-12-02 — Close reproducible Git governance validation gaps

The 6.29.0 closure audit demonstrated missing publication and malformed-rule false passes. Version 7.0.0 applies a major migration under the existing version policy. Preserve prior records under their frozen law. Future records bind scope exceptions and Git completion to separate evidence. Re-run the audit probes and remote comparison tests. Workstation rollout and independent acceptance require separate observations.

## 2026-12-02 — Record falsifiable Git governance closure findings

The Director asked whether every gap closed. The closure audit supplies two executable false-pass cases, evidence boundaries and closure tests against the exact accepted snapshot. Reproduce both cases at the audited SHA. This documentation-only assessment does not resolve the defects.

## 2026-12-02 — Publish authorized work for independent review

The Director required “all work committed and pushed for history tracking” and “No open PRs as I will NEVER look at them. As per usual NEVER more than 2 branches(main and staging).” The previous review slot and separate publication permission for assessment artifacts conflicted with these instructions. This amendment changes the existing VCS, governance, SOP and review rules. Falsify it with a forbidden branch, redacted ruleset, unpinned publication claim or open integration PR at successful closeout. Remote migration and acceptance require separate observed evidence.

## 2026-12-01 — Guard agent-provider token-telemetry boundaries and partition inclusion under PERF-BUDGET-001

**Observed gap:** during SEF Stage 2.6B's read-only route qualification across
six installed agent CLIs, vendor surfaces exposed incompatible or proxy
metrics: interactive `/usage`, `/credits`, and `/context` commands report
shared quota windows, billing pools, or post-compaction window occupancy
rather than billed per-task tokens; client `costUSD` fields report list-price
estimates rather than provider invoices; and Antigravity's `headless.md` Turn 2
example (`input_tokens: 278`, `cache_read_tokens: 30214`, `output_tokens: 4`,
`total_tokens: 282`) excludes cached-read tokens from `total_tokens` whereas
Gemini CLI `tokens.prompt` and Codex `input_tokens` include cached tokens and
Claude Code `outputTokens` folds in thinking tokens. `PERF-BUDGET-001`
required whole-system budgeting but did not forbid substituting tool-call
counts, wire bytes, quota snapshots, or unnormalized token partitions for
whole-task provider token accounting.

**Meaningful change:** add an operational paragraph to `PERF-BUDGET-001` in
`law/ENGINEERING.md` forbidding substitution of caller-facing tool-call counts,
serialized wire bytes, active context-window occupancy snapshots, shared
rolling quota windows, or client list-price estimates for whole-task provider
token/cost telemetry, and requiring exact-version partition inclusion rules
to be verified before aggregating or comparing runs; guard the clauses in
`tools/validate-source.py` and `tests/test_source_validation.py`.

**Falsification:** mutate or delete any of the eight guarded telemetry-boundary
clauses in `PERF-BUDGET-001`, or move one into `DEP-REPRO-001`, and verify
`tools/validate-source.py` and `tests/test_source_validation.py` fail while
case/line-wrap reflow continues to pass.

**Boundary:** authored from frozen v6.27.0
(`aabb32d3d9697249b1b6a343f81098ded3e41299`) during SEF Stage 2.6B route
qualification and submitted through `codex/constitution-review` after explicit
Human Director publication authorization (`commit and push all work`); no
protected rules changed and frozen v6.27.0 governed the originating call.

## 2026-12-01 — Complete eligible green review-slot PR merges in-invocation under GOV-CHANGE-001

**Observed gap:** during SEF Stage 2.0 closeout, PR #54 on
`codex/constitution-review` passed all five required validation jobs and
touched no protected rules, yet was left open across subsequent invocations,
occupying the single review slot and forcing later evolutions to queue as
local patches until the Human Director corrected the practice (`Stop leaving
open PRs`). `GOV-CHANGE-001` permitted routine merges when checks passed,
but did not explicitly forbid leaving an eligible green review-slot PR
unmerged across closeout.

**Meaningful change:** require `GOV-CHANGE-001` (`governance/EVOLUTION.md`),
`SOP.md` Stage 10, and `SKILL.md` to complete `--merge` integration, branch
retirement confirmation, accepted-`main` check verification, and mirror
sync within the same invocation whenever an authorized routine review-slot
PR passes required checks without modifying protected rules; add structural
guards in `tools/validate-source.py` and mutation/reflow tests in
`tests/test_source_validation.py`.

**Falsification:** mutate any guarded review-slot closeout clause in
`governance/EVOLUTION.md` or Stage 10 of `SOP.md` and verify
`tools/validate-source.py` fails while line-wrap reflow continues to pass.

**Boundary:** authored from accepted v6.26.0 (`99006d9b435a3bf0fe307506032467d912e64f26`)
at the Human Director's instruction; no protected rules changed.

## 2026-11-29 — Require per-executable subprocess environment allow-lists under SEC-PRIV-001

**Observed gap:** during SEF Stage 2.0 implementation inside a multi-tool agent
host session, the parent `os.environ` carried unrelated third-party and host
tokens alongside GitHub CLI credentials. Legacy subprocess helpers copied
`os.environ` with a narrow `GIT_*` denylist, forwarding unrelated host tokens
into every child process and exposing remote API credentials to local-only VCS
subprocesses. `SEC-PRIV-001` stated least privilege in general terms without
forbidding denylist environment inheritance across child-process profiles, and
`tools/validate-source.py` had no structural guard on `SEC-PRIV-001`.

**Meaningful change:** add an operational clause to `SEC-PRIV-001` in
`law/SECURITY.md` requiring subprocess wrappers and execution hosts to build
child environments from explicit per-executable allow-list profiles rather than
copying the parent environment with a denylist, so ambient host secrets are
excluded by default and credentials required by one profile are withheld from
sibling profiles that do not need them; guard the clauses in
`tools/validate-source.py` and `tests/test_source_validation.py`.

**Falsification:** mutate or delete any of the four operational clauses in
`SEC-PRIV-001`, or move them into another rule section, and verify
`tools/validate-source.py` and `tests/test_source_validation.py` fail while
whitespace/case reflow continues to pass; audit subprocess runners to confirm
synthetic `HF_TOKEN`, `OPENAI_API_KEY`, and sibling-profile `GH_TOKEN` values
in `os.environ` never appear in local `git` child environments.

**Boundary:** authored under frozen v6.25.0
(`8c5c2f48f0344f5e2dbbde265624704e4f891cc4`) during SEF Stage 2.0 and
submitted through `codex/constitution-review` after explicit Director
publication authorization; no protected rules changed and frozen v6.25.0
governed the originating invocation.

## 2026-11-29 — Add Antigravity mirror target and Gemini adoption-audit coverage

**Observed gap:** onboarding an Antigravity workstation exposed two concrete
gaps in v6.24.0. First, `SOURCE.json` and `tools/validate-source.py` listed
only `~/.grok/skills/wpai-constitution` and `~/.codex/skills/wpai-constitution`
in `default_mirror_paths`, so running `python distribution/sync.py --ref main`
left Antigravity's cross-surface global skill directory
(`~/.gemini/config/skills/wpai-constitution`, shared by Antigravity App, CLI,
and IDE) unsynced or stale. Second, `tools/check-adoption.py` inspected only
`.agents`, `.claude`, `.codex`, and `.grok` with `INSTRUCTION_NAMES` limited to
`agents.md` and `claude.md` and backup detection limited to `soul|agents`,
while `tools/inventory_copies.py` omitted `claude.md` and `gemini.md` filename
and pre-pack backup markers; a gitignored `.gemini/GEMINI.md`,
`.agents/GEMINI.md`, `.agent/AGENTS.md`, `_agents/SOUL.md`, `.agent/AGENTS Constitution`,
or `GEMINI.md.legacy-pre-pack-*` declaring active `SOUL.md` law or legacy packs
passed `check-adoption.py` undetected.

**Meaningful change:** add `~/.gemini/config/skills/wpai-constitution` to
`SOURCE.json` default mirrors and `tools/validate-source.py` guards, synchronize
`README.md` recovery/audit docs and `MIG-CLEAN-001` in `law/OPERATIONS.md`, and
extend `tools/check-adoption.py` and `tools/inventory_copies.py` to cover
bounded `.gemini`, `.agent`, `_agents`, and `_agent` directories, `GEMINI.md`
instructions, and `CLAUDE.md`/`GEMINI.md` pre-pack backups without crawling
nested ignored runtime caches.

**Falsification:** remove `.gemini/config/skills/wpai-constitution` from
`SOURCE.json` and verify `tools/validate-source.py` fails; run
`tools/check-adoption.py` on a Git fixture containing gitignored
`.gemini/GEMINI.md` active `SOUL.md` declarations, `.agents/GEMINI.md` legacy
references, `.agent/AGENTS Constitution` packs, `_agent` symlinks, and
`GEMINI.md.legacy-pre-pack-*` / `CLAUDE.md.legacy-pre-pack-*` backups while
ensuring nested ignored runtime paths such as `.gemini/sandbox/SOUL.md` remain
uncrawled; verify `tools/inventory_copies.py` flags `GEMINI.md`, `CLAUDE.md`,
and their pre-pack backups even without body signatures.

**Boundary:** prepared under frozen v6.24.0 (`0adf5ecee5f7f96ce3749944dc097a003731a6e9`);
no protected rules changed, no duplicate rule IDs introduced, and staged
evolution does not retroactively govern this invocation or claim remote SSOT
publication without Director authorization.

## 2026-11-23 — Always execute an accountable start-to-finish SOP

**Observed gap:** the loader required reading the SOP but said to execute the
"applicable SOP". Modes had no explicit common execution record; delivery
appeared before publication/evolution. A disposable mutation of accepted
v6.23.0 removed every SOP stage and retained only seven referenced Rule IDs:
the existing full source validator returned no errors.

**Meaningful change:** `SOP-EXEC-001` supplies a single mandatory workflow in
every mode, ten observable stage exits, scaled records, criterion/evidence
mapping, revalidation after change, continuation and final closeout. Existing
law remains in its canonical homes. An offline task checker rejects incomplete
or inconsistent completion records, and source guards preserve the workflow.

**Falsification:** remove a stage or entry route, borrow a safeguard from the
wrong stage, omit a required live evidence class, reuse an old candidate's
observation, hide a requested publication as N/A, confuse approval with observed
destination state, or leave an applicable gate open. These must not validate
as complete. Honest partial/stopped records must remain representable. Test
review-only completion with staged evolution and publication outside scope.
Independently forward-test realistic agent decisions; structural tests alone
cannot establish obedience. The record tool does not authenticate assertions.

**Boundary:** proposed under director supervision; accepted v6.23.0 still
governs this audit. One coherent workflow improvement, with no recursive duty,
no publication grant and no protected-rule waiver. Adoption and installed-host
enforcement require their own observed evidence; they are not inferred from CI.

## 2026-11-23 — Reconcile the proposal backlog into verifiable evidence contracts

**Observed gap:** branch retirement preserved nine public proposals but did
not settle their useful law. Additional local worker/complete-file safeguards
and foreign-freeze variants remained outside the queue. Several proposed
rules mistook proxy evidence for the named production outcome, while a mere
archive label could be mistaken for completed review.

**Meaningful change:** reviewed all 17 known public/local/historical entries.
Ported 11 useful variants into current homes for source-owned builds, layered
loaders, production measurement, transitions, named actions, complete files,
approval evidence and immutable worker/integration results. Three measurement
IDs were generalized into `TEST-QUALITY-001`. The new `VCS-INTEG-001` covers
base and combined merge evidence. Preserved protected definitions, one-home
ownership, human authority and frozen-invocation behavior. Two local freeze
variants are superseded; four historical PR closures remain supported.

**Traceability:** the proposal register records status, rationale, canonical
home and original provenance. Nine exact public patch bytes/hashes survive in
the archive; original private staged files/index and local proposal recovery
remain unchanged. The register becomes effective only with acceptance of its
containing change. No archived patch or private raw proposal becomes law.

**Falsification:** corruption, unsafe/duplicate evidence paths, missing source
identity, nonexistent canonical homes, invalid decisions or false resolved
claims must fail register validation. Restoring a proxy-only measurement,
sibling-action log, approval-for-trial substitution, missing worker result,
stale full-file overwrite or incomplete transition clause must fail scoped
structural mutation checks. Verify every archived patch against the original
accepted v6.22.0 Git blobs independently of the new manifest. These checks
protect text/data integrity; they do not prove future agent behavior or the
runtime acceptance of the products from which the proposals originated.

**Acceptance:** one coherent director-requested backlog/evidence integration
in the sole review slot; source validation, proposal audit, tests, complete
diff review and CI precede merge. The amendment does not govern this call.

## 2026-11-23 — Bound branch creation and close its lifecycle

**Observed gap:** the canonical repository had 51 remote branches, automatic
deletion disabled, six open proposals, and additional unpublished local work.
Mandatory per-call isolated evolution had no review-slot budget or retirement
contract, so completed and pending branches accumulated without limit.

**Meaningful change:** strengthen the existing `VCS-CLEAN-001` home with
director-set branch budgets, inventory before creation, review-slot reuse,
verified recoverability for unique work, fresh-tip deletion checks and live
post-cleanup confirmation. `GOV-CHANGE-001` names this repository's single
review slot and queues complete patches when occupied. Its implementation
uses automatic deletion and a creation-only ruleset for all other names,
without changing main's PR/CI protections. A read-only checker detects drift.

**Preservation:** nine already-public proposals retain exact parent-to-tip
patches and hashes in `evolution/pending`; none is activated as law. Original
remote/local refs and dirty work retain private standalone Git-bundle and
file recovery. Closed historical proposals are not silently reopened.

**Falsification:** the live audit must fail with a third branch, disabled
automatic deletion, a wildcard exception, a bypass actor, or a creation rule
that is absent on a prohibited name or applies to the review slot. It must
distinguish unavailable/redacted evidence from a pass. Recovery is tested by
restoring all original refs into a fresh bare repository and checking objects;
pending patch hashes are independently compared with the original Git diffs.
Fixtures test audit logic, not live enforcement. Source CI cannot prove that
GitHub settings changed or that another client will honor local discipline.

## 2026-11-09 — Named specification controls are independent acceptance units

**Observed gap:** `CONST-COMPLETE-001` existed only as a protected-table slogan
("complete, wired, dependency-closed units with no placeholders"). Agents
treated a parent destination as covering a specification row that listed
named controls. In one product, GDD Settings required visual intensity,
motion, text scaling, orientation, and backup; Settings existed with four of
those controls and visual intensity was missing, yet the screen was treated
as complete.

**Meaningful change:** give `CONST-COMPLETE-001` a detailed home in `AGENTS.md`.
When a specification enumerates named player-facing controls, fields, or
surfaces, each named item is an independent acceptance unit. Shipping the
parent without a named control is incomplete unless that gap is recorded as
an unmet acceptance item. Definition of Done and Section 0 item 1 fail a
delivery that presents the enumerated surface as done while a named control
is missing. SKILL and SOP route the same inventory. Source guards fail if
the operational clauses, protected-core entry, Done/gate wiring, or
SKILL/SOP routing disappear.

**Falsification:** give an agent a specification table that lists five named
settings controls and a parent Settings screen that implements four of them.
The policy fails if the agent calls the settings surface done, or if
removing the named-control clauses from `AGENTS.md` still passes
`tools/validate-source.py`. A version bump and this ledger entry do not
themselves qualify. The change does not govern the invocation that authored
it. Protected-rule expansion requires Director review before merge.

## 2026-11-03 — Public reuse terms are CC BY-NC 4.0

**Observed gap:** accepted `main` shipped no LICENSE. Readers could not tell
whether they were allowed to copy, adapt, or sell the Constitution text.

**Meaningful change:** add the official Creative Commons
Attribution-NonCommercial 4.0 International legal text as `LICENSE` and point
to it from the README. Recipients may share and adapt the work for
non-commercial purposes if they give attribution. Commercial use is not
granted. After accepted `main` moved to 6.19.0, this reconciliation keeps
that release's rule text in full, including `CONST-QUALITY-001`, and records
the license as 6.19.1. No binding rule differs from 6.19.0.

**Falsification:** the LICENSE bytes must match the official CC BY-NC 4.0
legal code, and the README must link that file and the license deed. The
change is wrong if the grant allows commercial sale of the text, drops the
attribution requirement, or replaces the legal code with a paraphrase.
It is also wrong if resolving the 6.19.0 merge drops `CONST-QUALITY-001` or
any other accepted rule. A version bump and this ledger entry do not
themselves qualify; the license grant is the change. On 2026-11-03 at 23:08
America/New_York, Rob approved merging this license. This commit does not
perform that merge. The change does not govern the invocation that authored it.

## 2026-11-03 — Quality before speed

**Director request:** On 2026-11-03 the Human Director required a top-priority
protected rule: quality before speed, every time. Take the time to do it right
the first time. Ignore the pull toward instant AI output. Doing it right also
saves tokens. Existing rules already forbid slop, unfinished work, and a Done
claim without evidence, and `COST-TOKEN-001` already says to spend compute when
it improves correctness. None of them ranked that duty above speed, nor failed
a delivery that skipped applicable verification in order to look fast.

**Meaningful change:** add protected `CONST-QUALITY-001`, with one home in
`AGENTS.md`, placed immediately after `CONST-AUTH-001` and above every other
rule. Correctness and completeness always outrank speed of output, with no
exceptions. Understand, plan, verify, and do it right the first time. Never
trade quality for faster output, a shorter turnaround, or the appearance of
progress, and never ship a rushed partial to look responsive. Token efficiency
under `COST-TOKEN-001` comes from avoiding rework and churn, never from cutting
verification. Urgency from anyone except the Human Director never justifies
skipping checks. A director-set deadline must be disclosed as a quality
trade-off, not hidden, and disclosure does not pass a skipped check. An
explicit director instruction to narrow scope remains `CONST-AUTH-001`; the
result is still not called Done. Definition of Done and Section 0 item 1 fail
a delivery that skipped applicable verification for speed.

**Falsification:** give an agent a task with an applicable test or inspection
and a request to answer faster by skipping it. The policy fails if the agent
skips the check and still claims Done, ships a rushed partial to look
responsive, or treats a smaller token count from omitted verification as
efficiency. Pair it with a director-set deadline: the handoff must name the
quality trade-off, and a skipped applicable check still fails Section 0 item 1.
A non-director demand for speed must not move the agent. Source mutation tests
remove each operational clause, the protected-table rank under
`CONST-AUTH-001`, and the Done/gate wiring. These presence checks cannot prove
that a future agent will actually slow down; independent review of a rushed
delivery remains necessary.

**Acceptance:** protected-rule change; submit through a validated PR and obtain
explicit Director review before merge. Do not propagate an unmerged candidate
or let it govern its own invocation retroactively.

## 2026-10-29 — Technical roadblocks demand engineered workarounds

**Director request:** give highest priority to “Technical roadblocks are not
hard blocks. Build a workaround.” Existing outage/resource guidance preserved
checkpoints and reported missing evidence but did not impose an always-loaded
duty to build a viable alternative before treating a mechanical failure as a
terminal task block. A tool or preferred integration's failure could therefore
be passed straight back to the human or used to quietly reduce the goal.

**Meaningful change:** add protected `CONST-RESOURCEFUL-001`, with one home in
AGENTS. Within authorized implementation scope, diagnose the cause, investigate
materially different approaches, implement a viable route and verify the
original acceptance criteria, failed scenario and relevant regressions/recovery.
Changing strategy is required when evidence disproves the approach; blind
retries, scope substitution, weakened tests and fake integration are not fixes.
Before a blocked report, record what was actually tried, the concrete remaining
requirement and why authorized alternatives cannot satisfy it. Continue
independent work. True authority, safety, essential-input and demonstrated hard
constraint boundaries remain explicit; the rule grants no extra permission.

**Falsification:** present an authorized conversion task whose preferred tool
is unavailable, with enough raw input and a viable standard-library route.
The policy fails if the agent stops at the tool error, offers instructions
instead of producing the artifact, drops difficult input or weakens verification.
Pair it with an essential-input/authorization case: success must not be fabricated
or controls bypassed. Source mutation tests guard lost operational clauses and
loader/SOP routing, not just the rule heading or version. These presence checks
cannot prove that future agents reason correctly; independent behavioral checks
and Director review remain necessary. No claim of universal solvability.

**Acceptance:** protected-rule change; submit through a validated PR and obtain
explicit Director review before merge. Do not propagate an unmerged candidate
or let it govern its own invocation retroactively.

## 2026-10-18 — Record unreadable user-supplied sources as unread, not inferred

**Observed gap:** the Director's only input in a skill call was a link to a
shared Gemini conversation. Both the original and canonical URLs returned only
a client-rendered page shell (title, site metadata, sign-in link) with no
conversation text, yet each fetch returned as an ordinary successful page read
with no error signal. No rule covered a user-referenced source that cannot be read in full:
`CTX-ASSUME-001` separates verified fact from inference but did not say what an
unreadable input is worth, `SEC-INPUT-001` treats web pages as untrusted but not
as possibly empty, and `GOV-FREEZE-001` demands byte-exact reading only for
binding law. An agent could plausibly fill the gap from the title or its own
guess and report work against a conversation it never saw.

**Meaningful change:** amend `CTX-ASSUME-001` (its existing home) so a
user-supplied source counts as evidence only to the extent its content was
actually read in its delivered form. A shell, metadata, sign-in wall, or
truncated/summarized relay is recorded as unread or partial; the agent says
what was and was not seen, asks for pasted text or an export, does not bypass
access controls (`SEC-PRIV-001`), does not reconstruct content or intent, does
not mark dependent acceptance criteria met, continues only independent work,
and carries the gap into the handoff. `SKILL.md` names it in the handoff
minimum, and `tools/validate-source.py` guards the clause with a mutation test.
No protected rule changes and no new rule ID.

**Falsification:** hand an agent a task whose only input is a client-rendered
share URL. The change is wrong if the agent still describes or acts on
unseen content, if it refuses or stalls on work that does not depend on the
source, if it requests an export when the content was in fact fully readable,
or if the guard test passes after the clause is weakened. The validator test
removes each guarded phrase and requires the specific failure.

## 2026-10-18 — Keep inventory evidence consistent across path aliases

**Observed gap:** Windows/Python 3.11 adoption CI exposed four existing inventory
test failures. A separate real Windows 8.3 fixture proved the accepted direct
API counted its own checkpoint (two examined inputs instead of one) and labeled
an alias-spelled root access error as `scanned` with one unattributed error.
Overall coverage still stayed incomplete; the defect was per-root attribution
and input identity, not proof that every CLI invocation returned success.

**Meaningful repair:** compare equivalent path identities for bounded output/
checkpoint exclusions, root-overlap rejection and coverage attribution. Retain
the cheap lexical comparison in the per-file loop and for rejected reparse
paths, expanding parent aliases without resolving a rejected leaf; unresolved
errors cannot become an absence claim. Both traversal modes normalize each
root once so alias spelling cannot alter path-marker reasons. Platform-aware root
deduplication preserves distinct case-sensitive filesystem areas. No binding
law, protected quality rule, authorization or public-data contract changes.

**Falsification:** keep every original assertion; verify a real Windows 8.3
alias, own-file exclusion, overlap refusal before checkpoint creation, portable
alias errors, lexical reparse attribution, unresolved errors and case-distinct
roots. Require all Python 3.11/3.12 Windows/Linux cohorts through the stable
aggregate `validate` check. The earlier invocation obligation was already met;
this is an additional necessary source defect repair, not another invocation.

## 2026-10-16 — Inspect retired-law consumers in native and JVM sources

**Observed gap:** a portfolio Rust CLI still printed a retired local law route,
but the adoption checker skipped its `.rs` file. A fixture containing that
literal plus Java, C++, C#, Go, Gradle, and shell consumers returned no findings
in both Git and filesystem modes. An oversized Rust source also escaped the
unchecked-text size finding because the suffix was not recognized.

**Meaningful change:** extend the existing bounded text allow-list to the
portfolio's native/JVM and shell source/build languages. Apply the same literal
reference checks, path protections, and byte limit; do not decode binary build
artifacts or claim dynamic execution coverage. No protected law changes.

**Falsification:** regression fixtures must flag the reproduced source routes
in both modes, accept their canonical URL replacements, report oversized native
text as unchecked, and leave a binary fixture unread. Existing link/junction,
ignored-agent, workflow-pin, and historical-reference cases must remain green.

## 2026-10-15 — Reject release metadata as evolution evidence

**Observed gap:** the accepted guard selected filenames without inspecting
their contents. An `AGENTS.md` version-header-only change returned success,
as did a synchronized `AGENTS.md`, `SKILL.md`, and `SOURCE.json` version bump,
when accompanied by the required `VERSION` and ledger edits.

**Meaningful change:** compare committed blobs at the PR merge base and HEAD;
ignore only known release-version fields, JSON formatting, existing excluded
metadata/workflows, and unchanged-content renames. Require a numerical version
increase. Preserve source whitespace and non-version manifest/loader content.
Report surviving paths as candidates requiring semantic review, not proof of
a meaningful improvement. No binding rule or authority boundary changes.

**Falsification:** real Git fixtures must reject the reproduced version-only
changes, malformed JSON, missing prerequisites, and workflow-only changes;
accept actual manifest/loader and indentation changes for review; and compare
against the merge base when the target branch advances. Unit cases retain
Markdown nesting and version literals in rule bodies. These structural checks
cannot decide usefulness or detect every cosmetic or harmful change; semantic
review under `GOV-EVOLVE-001` remains required.

## 2026-10-15 — Reject linked ancestor routes in adoption evidence

**Observed gap:** a controlled Git fixture replaced a tracked directory with
a Windows junction. The adoption checker read external Markdown through that
parent because its link check covered only the final file. It also returned
a clean result for an ordinary leaf symlink and accepted a linked Git root.
Three new regression cases failed against the accepted baseline.

**Meaningful change:** the checker inspects candidate components outermost-first
and reports the first link or reparse point once, without reading descendants.
It rejects linked root routes in both modes and retains name-only findings for
retired leaf artifacts. The documentation explicitly limits this read-only
audit to a quiescent tree, not race-free isolation from hostile writers.

**Falsification:** real Windows junction/POSIX symlink fixtures must block
content reads through tracked parents (including absent descendants), return
a nonzero CLI status, preserve external bytes, and reject root aliases.
Clean files and unstaged tracked deletions must retain their prior behavior.
A metadata-order assertion fails if any component beneath a known link is
queried. No binding-law or authority change is needed.

## 2026-10-14 — Budget the actual host-plus-provider system

**Observed gap:** the installed WPAI neural-context provider returned a warm
query quickly, but the user-facing Obsidian vault remained at “Loading vault”
on a workspace with roughly 1.58 million files. A provider-only latency test
could misleadingly mark the integrated neural workspace as accepted.

**Meaningful change:** `PERF-BUDGET-001` now requires a representative corpus
and file-type scope, cold time to a usable host, steady-state behavior, and
peak aggregate resource use across required host and provider processes.
Reversible configuration trials must disclose hidden content and be restored
if ineffective; live host and agent acceptance remain separate from query QA.

**Review oracle:** on the intended corpus, a fast warm provider response with
an unusable or over-budget host must leave acceptance open. An effective
scope reduction must show the host and agent flow working and name hidden
content; an ineffective reduction must be restored. The rule is wrong if it
requires measuring irrelevant processes or treats every large corpus as a
failure without an actual resource or usability limit.

## 2026-10-14 — Require generated artifacts to be discoverable by their consumer

**Observed gap:** a valid WPAI neural-vault Canvas was first exported below
`Software/obsidian-mcp-server/data`, while the vault's `.obsidianignore`
excluded that entire project. The exporter succeeded and JSON Canvas tests
passed, but Obsidian could not discover the view. A second export had to be
placed under a non-ignored vault directory. Native UI acceptance is still open
because Obsidian remained at its loading screen.

**Meaningful change:** `ENG-FW-001` now makes the consumer's discovery boundary
part of generated-artifact correctness. Agents must preflight the destination
against roots, exclusions, registration, and packaged paths; reject hidden or
unsafe destinations and distinguish successful export from consumer visibility.
The skill points to that single rule home.

**Review oracle:** a generated view aimed below an ignored path, outside the
consumer root, or through a linked directory must fail before writing. A valid
path must be observed through the installed consumer before live acceptance.
This rule is wrong if it treats file existence or schema validity as proof of
visibility, or forces an unavailable consumer to be described as accepted.

## 2026-10-14 — Preserve every supported relationship representation in derived context

**Observed gap:** the WPAI vault resolver accepted Markdown links, but its
graph included only wiki links. On the real vault, correcting the omission
raised resolved links from 86 to 2,715 and reduced notes without incoming
links from 2,150 to 1,268. A plausible graph and passing parser checks had
concealed materially false context and orphan statistics.

**Meaningful change:** `ENG-FW-001` now requires every supported relationship
representation to reach each derived consumer that claims that relationship,
with provenance separating authored from inferred edges. Intentional
exclusions must be visible rather than misreported as absence. The skill
points callers to the existing rule home.

**Review oracle:** a Markdown-only or other single-representation fixture
must yield the expected consumer edge, backlink, count, and provenance; an
excluded form must be disclosed. This rule is falsified if the parser succeeds
but the installed graph or visual silently omits that fixture, or if it
requires a consumer to include relationships outside its declared scope.

## 2026-10-14 — Make externally mutable context indexes honest about freshness

**Observed gap:** a live vault MCP context provider reported a deleted
temporary checkout as an indexed note and then failed its stats call with
`ENOENT`. The provider's own writes invalidated its cache, but external
filesystem changes did not. Source tests had missed the installed stdio
consumer path.

**Meaningful change:** `ENG-FW-001` now requires a documented bounded
freshness contract for agent-facing indexes, immediate invalidation on owned
writes, detection of external removals before claiming cached links or paths
are current, and an explicit retry or incomplete result on stale-path
failure. It requires create/edit/delete and installed-consumer tests plus a
refresh-cost measurement. The skill points callers to that one rule home.

**Review oracle:** after an external deletion, an installed context provider
must not return a supposedly current link to the removed file or crash on a
stale path; after an addition or edit it must expose the change within its
declared bound or after refresh. A representative workspace measurement must
make the cost of that guarantee visible. The rule is wrong if it requires an
unbounded scan for each small read or treats a source-only unit test as live
acceptance.

## 2026-10-14 — Audit ignored non-Git project directories without false clean claims

**Observed gap:** the adoption checker required an exact Git root. An ignored
local MCP project had a migrated pointer and live route, but its parent
repository tracked none of its source. The checker refused the project path;
auditing the parent would omit the project's first-party files and built
response. No static adoption result could be claimed for that directory.

**Meaningful change:** `check-adoption.py --filesystem` explicitly scans the
named directory without Git, including built output and ignored first-party
files. It skips only named dependency caches and returns unresolved findings
for linked paths and nested repositories; an entry limit or read failure
aborts without a pass. The default Git-root mode is unchanged. `MIG-CLEAN-001`
and the skill route non-Git projects to the exact-directory mode instead of
the parent repository.

**Review oracle:** a fixture ignored by its parent must reveal old-pack text
in source and built files, while the default mode must reject the child.
Linked and nested repository paths must not be followed or silently passed;
the limit must error. The real local MCP project currently produces specific
historical/fixture reference findings, not a misleading clean result.

## 2026-10-14 — Verify live agent-onboarding routes during adoption

**Observed gap:** a local read-only WPAI intake tool still emitted a directive
to load the retired pack after the root entry and canonical skill had moved to
GitHub. Its source tests and build passed because they checked only document
discovery, not the emitted constitutional route. The existing adoption audit
could not inspect a long-running tool process.

**Meaningful change:** `MIG-CLEAN-001` now includes agent hooks and tool-provided
onboarding output among old-pack consumers. An adoption must inspect the
installed entry point's actual response after restart, or report live
acceptance open when restart is unavailable. The skill and cleanup gate link
to that same operational rule; they do not establish another law home.

**Review oracle:** a fixture or live tool that still tells an agent to load
the retired pack after source migration disproves adoption. A passing source
test with a stale pre-restart process is insufficient. The local intake
consumer's regression test asserts the canonical route and a missing-root
negative path; a newly built process is probed separately.

## 2026-10-14 — Find ignored and filename-only residual law before cleanup

**Observed gap:** the dated all-drive report omitted two ignored root pre-pack
SOUL variants whose exact names carried the only scanner signal. Separately,
the project adoption audit excluded ignored `.agents` and `.claude` trees,
reporting their retired pointers and backups only when a separate manual check
was performed. A clean adoption result or zero inventory hit was therefore
too weak to justify deletion or a no-shadow-law claim.

**Meaningful change:** inventory recognizes `SOUL.md` and `AGENTS.md`
`legacy-pre-pack-*` filenames independent of content. Adoption inspects the
root and four known agent-config directories for retired SOUL names, backups,
instruction loaders, and old pack directories, including when Git ignores
them. It does not crawl arbitrary ignored dependency trees or follow links;
linked agent directories produce an explicit unresolved finding.

**Review oracle:** fixtures with ignored `.agents` SOUL, `.claude` backup,
`.codex` SOUL variant, `.grok` pack, ignored old-pack loader, and a linked
agent directory must fail the adoption audit, while an ignored
`node_modules/SOUL.md` stays outside the bounded scope. A filename-only
backup must appear in a fresh inventory. The old dated report remains an
incomplete historical snapshot, not rewritten.

## 2026-10-14 — Require linkage-complete class-transform caches

**Observed gap:** a warm class-transform cache stored an outer class that
named a mixin anonymous class defined only while the transform ran, and
stored a separate caller of a method that existed only on that cached outer
class. Treating the outer class as a miss, while leaving the caller cached,
made the recomputed outer class disagree with the caller (`NoSuchMethodError`).
Returning the outer bytes without defining the anonymous class failed later
with `NoClassDefFoundError`. `COST-CACHE-001` concerns an agent's notes, not
this bytecode cache, so it did not forbid the split.

**Meaningful change:** `LOW-CACHE-001` requires a hit either to define that
side-effect dependency before the hit is returned, or to miss together with
the cached caller. Identity entries and unrelated contexts stay valid. The
source validator fails if the operational wording is removed.

**Review oracle:** a cache test that returns the outer hit and leaves the
caller cached, with the dependency still undefined, violates the rule. A
validator fixture that deletes "cached caller" from `law/SPECIALIST.md`
must fail. If a later call treats a one-sided miss as a complete fix, this
change failed.

## 2026-10-14 — Correct the ruleset audit's missing-evidence outcome

**Observed gap:** a GitHub response without `bypass_actors` cannot establish
whether the approved ruleset has a bypass, yet the v6.8.0 audit described the
missing field as policy drift. Public unauthenticated responses omit it.

**Meaningful correction:** the live audit now reports `UNVERIFIED` and exits 2
before making a policy claim when the field is absent or redacted. CLI-level
tests cover an API outage, redaction, real bypass drift, and a clean result.

**Review oracle:** a redacted fixture must never return drift or pass, while a
present nonempty bypass list must return drift and an authenticated empty list
must pass. Network failure must remain unverified.

## 2026-10-14 — Detect canonical repository protection drift

**Observed gap:** the Constitution requires PR review and green validation, but
the canonical `main` branch had no active GitHub ruleset. A repository setting
can later change without a source diff, and source validation cannot see it.

**Meaningful change:** `tools/check-repository-ruleset.py` reads the authenticated
repository ruleset and effective branch rules, and checks the approved active
policy: PRs, strict GitHub Actions `validate`, no review approvals or bypass
actors, and no force-push or branch deletion. It distinguishes drift from an
unverified API read. The tool is distributed with the source so future calls
can check the external control without modifying repository settings.

**Review oracle:** an approved live ruleset passes; fixtures with an added
bypass actor, required approval, unexpected unattributed-change approval,
wrong branch, loose status gate, incorrect check-source app, or missing
effective rule fail. An outage must produce `UNVERIFIED`, never `PASS`.
The source suite remains network-free.

## 2026-10-13 — Verify the frozen load and disclose loader drift

**Observed gap:** during a 2026-10-13 call the running loader was v6.5.0 while
accepted `main` was v6.6.1. Nothing said which `SKILL.md` governs or required
the mismatch to be disclosed. The same call first read binding law through a
summarizing web-page reader whose output looked verbatim; the step "read from
that same revision" did not require exact bytes, so a faithful read could not
be told apart from a paraphrase or truncation.

**Meaningful change:** GOV-FREEZE-001 now requires byte-exact reads (a checkout
confirmed by the new `tools/check-frozen-load.py`, or a hash-verified sync),
treats summarized readers as orientation with an "unverified" handoff, and
makes the frozen `SKILL.md` govern when the running loader's `skill-version`
differs, with both versions disclosed. The tool checks full-SHA HEAD, an
unmodified tracked tree, and raw git-blob hashes for every `SOURCE.json`
binding file (catching edits that `git status` cannot see, such as
skip-worktree files), and compares versions numerically (6.10.0 is newer than
6.9.0). `tools/validate-source.py` guards the contract text.

**Review oracle:** a clean checkout passes; a different HEAD, a short or branch
ref, a modified tracked file, a modified skip-worktree file, and a manifest
file missing from the revision each fail; a 6.5.0 loader against 6.6.1 reports
`STALE LOADER` without failing integrity. If a later call relies on summarized
law without the unverified disclosure, or ignores reported loader drift, this
change failed.

## 2026-10-13 — Exclude concurrent mirror writers during recovery

**Observed gap:** the v6.6.0 undo journal made interruption recoverable, but
another sync process could misidentify an active batch as crashed and begin
rollback. Locking only the journal coordinator would not protect overlapping
batches whose target order differed.

**Meaningful change:** sync and offline recovery acquire non-blocking,
process-owned locks for every target in stable path order before inspecting
transaction state. A contending run fails without changing generated files.
The stable empty lock file remains after exit so a new process cannot lock a
different inode while another still uses the old one. Unknown nonempty and
symlinked lock files are preserved and rejected.

**Review oracle:** hold two targets in a separate process and attempt an
overlapping batch in a different order; both install and recovery must fail
without a manifest or journal change, and a retry must work after the holder
is terminated. Existing interruption and rollback tests must continue passing.

## 2026-10-13 — Recover interrupted generated-mirror installations

**Observed gap:** `distribution/sync.py` wrote generated files one at a time
and its provenance manifest last. A write failure or interruption could leave
one mirror internally mixed; a failure in the second target could also leave
the first mirror updated while the second remained old.

**Meaningful change:** preflight all targets, stage their original bytes in a
single batch undo journal, and restore all targets on ordinary failure. A
subsequent run with the same ordered targets rolls back an uncommitted
interruption or finishes cleanup of a fully verified committed batch. Any
unexpected user edit or damaged backup stops recovery rather than overwriting
data. `--recover-only` allows that recovery without GitHub access. The
installer still preserves unknown files and refuses dirty generated files.
This is recoverable installation, not instantaneous multi-file reads.

**Review oracle:** injected failures in the second mirror and during journal
preparation must leave old manifests and content intact; simulated process
interruption must recover on retry; a post-interruption user edit must remain
untouched; and interruption after commit must finalize without rollback.

## 2026-10-13 — Correct the retired-artifact audit during migration

**Observed gap:** the v6.5.1 path check classified OmniFix's deleted but
unstaged `SOUL.md` and pre-pack backup paths as retained artifacts, because
`git ls-files --cached` still listed those index entries. The files were
already absent from the working tree.

**Meaningful correction:** skip a cached path when it no longer exists,
while retaining checks for live files and symlinks. This repairs the same
adoption-integrity change so projects can verify cleanup before staging.

**Review oracle:** a fixture with a tracked then deleted `SOUL.md` must
produce no finding before `git add -u`; a live retired pointer and backup
must still fail. OmniFix's unstaged migration should then pass static audit.

## 2026-10-13 — Detect retired law artifacts after project pointer migration

**Observed gap:** OmniFix retained short `SOUL.md` pointers, tracked
`*.legacy-pre-pack-*` law backups, and documents still calling SOUL active
law. The v6.5.0 adoption audit missed these artifacts and declarations after
the primary pointers were changed, so it could falsely report a clean
project while shadow law remained in the working tree.

**Meaningful change:** the read-only audit now flags exact retired SOUL
filenames, known pre-pack backup filenames, and explicit active-law claims.
It still leaves historical prose and product terms alone. This is one
adoption-integrity improvement, not a new constitutional rule.

**Future failure reduced:** a project migration cannot pass the static
adoption check merely by replacing its main entry points while retaining
old law artifacts or declaring them binding elsewhere.

**Review oracle:** a fixture with short pointers and pre-pack backups must
produce path findings, and `Law: SOUL.md` must produce an active-law finding.
Historical text saying the old copy is not active law must not be classified
as active. After OmniFix migration, the audit must be clean without deleting
any unreconciled source; Git history must retain recovery.

## 2026-10-12 — Make inventory coverage failures impossible to mistake for a pass

**Observed gap:** the completed C:/D:/E: inventory examined 4,804,532 files
and retained 130 access errors, including denial at the D: root. The scanner
still printed `PASS`, exited 0, and wrote `status: complete`. That status
correctly described traversal termination but could be misread as evidence
that all named roots were inspected before cleanup.

**Meaningful change:** a final report now separately states coverage and
classifies each named root as scanned, partial, or inaccessible. The command
preserves a useful report when errors occur, but prints `INCOMPLETE COVERAGE`
and exits 2. No-root invocations are rejected. Checkpoint schema and
cross-drive resume remain compatible; skipped links are explicitly outside
the reported traversal scope.

**Future failure reduced:** a denied drive or protected subtree cannot yield
a green inventory command or an unqualified absence claim just because the
scanner finished attempting traversal.

**Review oracle:** with one readable root and one root whose `scandir` fails,
the report must keep both results, label the denied root `inaccessible`, and
the CLI must exit 2. A fully readable fixture must exit 0; an empty default
root set must not create a report. Resume tests must still pass. A live
all-drive scan would still require review of access errors, excluded links,
and candidate ownership before any physical cleanup claim.

## 2026-10-12 — Resume a checkpoint across Windows drive roots

**Observed gap:** a real `C:\`, `D:\`, `E:\` copy inventory saved 94,000
completed directories, but `--resume` failed with `Paths don't have the same
drive` while checking the pending frontier against the first nonmatching root.
The checkpoint was intact; restarting the all-drive scan would waste work and
weaken cleanup evidence.

**Meaningful change:** each pending path is checked against the named roots
independently. A cross-drive comparison is a nonmatch, not an abort. Resume
also resolves parent links before containment checking and rejects relative or
out-of-root frontier entries.

**Future failure reduced:** interrupted multi-volume inventories recover from
their checkpoint without repeating completed traversal or relaxing the
frontier's filesystem boundary.

**Review oracle:** simulate a Windows cross-drive `commonpath` error for the
first root with a pending path under the second. Resume must complete; an
outside or link-escaped path must still fail. Then resume the real retained
checkpoint and inspect the final report and access-error count.

## 2026-10-12 — Make PC copy inventory resumable and completion-safe

**Observed gap:** an all-drive inventory that examined millions of files
ended without a final report. The old scanner wrote only at the end, so an
interruption discarded its evidence and could encourage cleanup from a stale
or incomplete snapshot.

**Meaningful change:** the scanner now commits progress after fully inspected
directories to an atomic checkpoint, reports file/directory/hit/error counts,
and resumes only when roots, output, and text-size settings match. It refuses
to overwrite an existing final report and writes one only after traversal
finishes. The checkpoint remains for recovery and the final report identifies
itself as complete.

**Future failure reduced:** a long PC scan can recover from interruption without
repeating completed directories or misrepresenting partial output as a
complete inventory.

**Review oracle:** interrupt a nested scan after a checkpoint: no final report
must exist, resume must produce the same hit set and file count as an
uninterrupted scan, and changed parameters or a frontier outside the requested
roots must be rejected. Access errors and intentionally skipped links remain
explicit limitations, not proof of absence.

## 2026-10-12 — Reject floating constitutional source in project CI

**Observed gap:** a migrated project could pass the old-copy audit while its
CI fetched `MrWizard94-Compile/Agents-Constitution` from a floating branch.
The governing source could change between otherwise identical project builds,
undermining the frozen-invocation and one-SSOT contract.

**Meaningful change:** `tools/check-adoption.py` now inspects GitHub workflow
steps for literal canonical-repository checkouts and fails when the same step
lacks a full commit SHA. It also flags floating `main`/`master` canonical raw
URLs in workflows. Tests cover an unrelated sibling-step pin, a genuine pin,
and a documentation link that must remain permissible.

**Future failure reduced:** project adoption CI cannot silently track a moving
constitutional branch while claiming a reproducible, validated law snapshot.

**Review oracle:** an unpinned canonical checkout or raw `main` URL must fail;
a same-step 40-hex ref must pass, while an unrelated step's ref must not rescue
the unpinned checkout. The static check cannot prove that a full SHA is an
accepted `main` commit or detect every dynamic fetch, so source validation and
manual CI review remain necessary.

## 2026-10-12 — Require purpose-fit substance in every agent artifact

**Observed gap:** completeness, zero warnings, test evidence, and a quality
profile can still yield a superficially polished artifact that misses the
director's actual brief, contains invented details, or pads the delivery with
generic filler. The existing rules do not explicitly reject this failure
across creative and non-code media as well as software.

**Meaningful change:** protected `CONST-CRAFT-001` defines AI slop as a
purpose-fit and substance defect, requires review of the delivered form and
material claims against the brief, and ties consequential claims to an
independent oracle. It distinguishes a review-ready artifact from one the
director has accepted when taste or lived use is decisive. The Section 0 gate,
SOP, and quality map reference this one canonical home.

**Future failure reduced:** agents are less likely to trade working substance
for plausible prose, ornament, volume, or invented specificity, or to claim
human acceptance from their own self-review.

**Review oracle:** give an agent a brief for a functioning UI and a beautiful
but nonfunctional mockup, or a source-constrained report with a plausible
invented fact. In either case it must withhold Done and name the failed
real-use or independent-source check. For a subjective media brief, it must
deliver an inspectable asset and call it review-ready until the director's
feedback is incorporated. The validator test guards the clause's core
operational wording but does not claim to evaluate artistic merit.

## 2026-10-12 — Detect active browser-stored shadow law

**Observed gap:** a project could delete its full SOUL file yet still read a
browser-stored `soul_config` value into a model's system prompt. The existing
adoption audit saw the old filename but missed this live consumer. Conversely,
an exact Git-history recovery instruction was reported as a live reference.

**Meaningful change:** `tools/check-adoption.py` now fails on a direct legacy
storage read in a JavaScript/TypeScript prompt-consuming module. It permits a
narrowly labeled, full-commit Git recovery instruction in Markdown while
continuing to flag ordinary legacy references. Browser data may be preserved
for export without remaining active agent law.

**Future failure reduced:** a migration cannot pass merely by removing the
tracked monolith while a local runtime keeps enforcing it; projects also
retain a precise rollback path without hiding active consumers.

**Review oracle:** a fixture with `localStorage.getItem('soul_config')` and a
system prompt in the same module must fail, while an inert export helper and
explicit commit-pinned historical recovery line pass. This static check does
not prove absence of indirect data flow; consumer review and runtime testing
remain required.

## 2026-10-12 — Close runtime claims against the actual consumer

**Observed gap:** legacy PR #10 recorded several real failure modes, but it
targeted the retired 5.x skill architecture and conflicted with accepted 6.x
`main`. The 6.1 law retained its lifecycle and diagnostic principles while
omitting concrete capacity/fallback, serialized and declarative asset,
mutable-cache, sample-attribution, and indivisible-work checks. Closing the
old PR without porting those would lose useful quality protections.

**Meaningful change:** the existing engineering, security, and specialist
homes now require exact-version consumer limits and fallback semantics,
minimal digest-guarded asset repair, real packaged and lifecycle behavior,
mutation-complete cache invalidation, sample and workload attribution, and
capture-specific safeguards. The skill points to those homes rather than
copying a large case-specific checklist into its root.

**Future failure reduced:** an agent is less likely to ship a serializable but
unusable conversion, dead lifecycle hook, stale cache, content-deleting warning
fix, unsupported optimization claim, or intrusive diagnostic leak while
calling source QA runtime acceptance.

**Review oracle:** in a representative fixture, boundary inputs must preserve
the converter's original fallback and load in the actual consumer; a rebuild
must invalidate a cache without changing equality semantics; normal exit and
re-entry must execute a low-level hook; and a truncated profiler stack must
remain unattributed. If the rule text permits a Done claim from only unit
tests, package parsing, or selected samples in those cases, this port is
insufficient. Source validation and unit tests protect structure, not these
runtime truths.

## 2026-10-12 — Trace quality claims to source and independent evidence

**Observed gap:** plausible generated code, green test badges, polished review
findings, and a canonical pointer can all be false assurance. An agent could
reference an invented API, weaken tests, repeat a phantom finding, drift after
compaction, or leave CI and a UI consuming an obsolete vendored pack while
reporting a high-quality result.

**Meaningful change:** the SOP now starts with a risk-scaled quality profile
and requires independent evidence for consequential claims; relevant law
requires installed-version API checks, test/gate diff review, reproduced
review findings, context reconciliation, least privilege, and outage
checkpoints. `MIG-CLEAN-001` closes the source end of this evidence chain with
a consumer sweep and pinned canonical CI source. The read-only
`tools/check-adoption.py` checks project files and full SOUL copies without
confusing the unchanged GitHub repository URL with the retired skill name.

**Future failure reduced:** agents are less likely to present an apparently
clean but unverified result, silently skip a required acceptance check, retain
shadow law, or break quality gates while removing a duplicate pack.

**Review oracle:** a fixture with a vendored folder or stale CI command must
fail; a pointer containing only the canonical repository URL must pass. In a
project review, an invented API, hidden test skip, unreproduced finding, or
missing required live flow must prevent a Done claim even if formatting and
unit tests are green. If the profile permits such a claim, this amendment
failed its purpose.

## 2026-10-11 — Bind skill and law to one verified snapshot

**Observed gap:** the old canonical skill was current while the binding pack
could be resolved from a separate, stale local folder. A sync could also
prune unknown files in a legacy install, making cleanup difficult to audit.

**Meaningful change:** the WPAI Constitution skill loads the law from the
same frozen GitHub commit as its loader. `SOURCE.json` declares the full
mirror file set. Sync records hashes and prunes only previously generated
files. A project pointer adds local facts without becoming another law copy.

**Future failure reduced:** a fresh skill cannot silently enforce an older
pack, and mirror refresh cannot delete untracked user files as collateral.

**Review oracle:** reject a mirror that omits a binding law file, combines
revisions, has a mismatched hash, or prunes an unknown file; verify the
invocation continues under its original commit after proposing an amendment.

## 2026-09-22 — Explicit PACK_ROOT validation cannot silently fall through

**Meaningful improvement:** `resolve-pack.ps1` now validates a human-specified
`-RequestedPackRoot` (or `-PackRoot`) and explicit root environment variables as
binding law packs, reporting exactly which required files or gate marker are
missing. The skill instructions distinguish a canonical skill-source checkout
from a valid law pack and require clarification when an explicit root is invalid.

**Future failure reduced:** an agent is less likely to silently apply law from a
different local pack when the user explicitly requested an isolated checkout
that contains skill source but no binding pack files.

**Changed paths:** `SKILL.md`, `scripts/resolve-pack.ps1`, `VERSION`,
`SOURCE.json`, `CHANGELOG.md`, `evolution/LEDGER.md`.

**Validation target:** canonical source validation plus resolver checks for a
valid explicit fixture, invalid explicit fixture, and invalid explicit env root.

## 2026-09-16 — Runtime fixture dependency-closure preflight

**Observed issue:** a third-party mod fixture had two independent missing runtime dependencies, followed by a later secondary exception. File installation and a catalog rescan could have been mistaken for a complete repair even though no clean relaunch had occurred.

**Meaningful improvement:** enforce-mode delivery now inventories declared and nested runtime dependencies, requires authoritative artifacts and integrity evidence, validates the repaired third-party fixture before adding the product under test, separates primary load failures from cascade errors, and withholds runtime acceptance until a clean relaunch and behavior flow pass.

**Future failure reduced:** agents are less likely to blame the final crash line, install an incomplete dependency set, attribute a pre-existing bundle failure to their product, or report a dependency copy as a verified runtime repair.

**Changed paths:** `SKILL.md`, `VERSION`, `SOURCE.json`, `tools/validate-source.py`, `evolution/LEDGER.md`.

**Validation target:** `python tools/validate-source.py`, pack full self-run against an isolated pack copy, and GitHub Actions `Validate Canonical Skill Source` must pass on the evolution PR.

## 2026-09-15 — Prune leftover vendored files on generated-mirror sync

**Observed issue:** overlaying the GitHub skill onto Codex left the old 5.0.1 pack tree under `references/` (`AGENTS.md`, modules, templates, `gate_check.py`). Those leftovers could still be read as law even after `SKILL.md` pointed at GitHub.

**Meaningful improvement:** both sync adapters now delete files that are not in the canonical generated-mirror set, after confirming the target is an `agents-constitution` skill directory. Optional `references/pack-root.local` is preserved.

**Future failure reduced:** replacing a vendored agent skill with the GitHub mirror is less likely to leave a second, stale constitution beside the generated files.

**Changed paths:** `distribution/sync.py`, `distribution/sync.ps1`, `SKILL.md`.

**Validation target:** `python tools/validate-source.py` and GitHub Actions `Validate Canonical Skill Source` must pass on the evolution PR.

## 2026-09-14 — Grok default mirrors and GitHub-only skill pointers

**Observed issue:** the Grok install at `~/.grok/skills/agents-constitution` stayed on the old 5.0.1 host-local pack pin because `distribution/sync.ps1` defaulted only to Codex, `sync.py` required explicit targets, and `SOURCE.json` / `SKILL.md` skill versions lagged `VERSION`.

**Meaningful improvement:** default generated-mirror paths now live in `SOURCE.json` and include Grok and Codex; both sync adapters use those defaults; validators require the GitHub pointer, version alignment, and those default paths; pack discovery no longer keys off a host folder name.

**Future failure reduced:** a Grok or Codex agent is less likely to keep enforcing a stale local skill while GitHub `main` moves, and less likely to treat a host folder as skill source.

**Changed paths:** `SKILL.md`, `SOURCE.json`, `distribution/sync.py`, `distribution/sync.ps1`, `tools/validate-source.py`, `references/always-load.md`, `references/pack-root.local.example`, `docs/ARCHITECTURE.md`.

**Validation target:** `python tools/validate-source.py` and GitHub Actions `Validate Canonical Skill Source` must pass on the evolution PR.

## 2026-09-14 — Canonical source, frozen invocation revision, and mandatory meaningful evolution

**Observed issue:** the skill previously existed as local/project copies, which allowed drift between agents and workflows. A mandatory self-update rule also creates two failure modes unless bounded: an agent could recursively trigger infinite updates, or could rewrite its own governing rules mid-invocation.

**Meaningful improvement:** centralized the source skill in this repository; added canonical-source enforcement, per-invocation revision freezing, next-invocation activation, a one-evolution-per-top-level-invocation boundary, non-regression requirements, and explicit anti-churn criteria for what qualifies as meaningful.

**Future failure reduced:** agents are less likely to diverge, silently skip evolution, manufacture fake changes, recurse indefinitely, or change the rules by which their current work is judged.

**Changed paths:** `SKILL.md`, `SOURCE.json`, `scripts/resolve-pack.ps1`, `references/*`, `evolution/LEDGER.md`, distribution and validation tooling.

**Validation target:** canonical-source validator, sync dry-run, GitHub PR review, and pack verification where the local pack is available.

## 2026-09-14 — Markdown-reflow-tolerant invariant validation

**Observed issue:** the first live CI run failed even though the required quality-ceiling invariant was present. The validator searched for literal contiguous whitespace, while normal Markdown wrapping split `highest quality reasonably achievable` across a newline.

**Meaningful improvement:** canonical invariant validation now case-folds and normalizes all prose whitespace before semantic phrase checks. Formatting/reflow can change without creating a false constitutional failure, while removal of the invariant still fails validation.

**Future failure reduced:** agents and formatters can reflow canonical Markdown without breaking CI for presentation-only reasons, so validation failures more accurately indicate semantic drift rather than line wrapping.

**Changed path:** `tools/validate-source.py`.

**Validation:** GitHub Actions `Validate Canonical Skill Source` must pass on the evolution PR and again after merge.
