# Proposal review register

Reviewed against accepted v6.22.0 (`c5331af55d3aadf30633c96ae2404845ec830723`).
The v6.23.0 review resolves all 17 known entries: 11 incorporated, two local
freeze variants superseded, two older PRs already covered and two obsolete.
No known proposal remains pending in this register. Decisions take effect
only after this change is accepted on canonical `main`.

The original nine public patches remain byte-exact in `archive/`, with their
original commits, parents and SHA-256 in `manifest.json`. **Archived patches
are historical evidence, not active law. Do not load or auto-apply them.**
Old versions, IDs and pack layouts inside a patch remain historical. The
current canonical homes below contain the reconciled requirements.

| Source | Disposition and canonical home |
|---|---|
| [PR #42](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/42) | Incorporated: fetched base, history preservation and combined integration in `VCS-INTEG-001` |
| [PR #44](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/44) | Incorporated: approval and observed-trial evidence remain distinct in `REL-HARDEN-001` |
| [PR #46](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/46) | Incorporated into `TEST-QUALITY-001`: production payload measurement and round-trip, separate from index/RSS |
| [PR #47](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/47) | Incorporated into `TEST-QUALITY-001`: authored sampling span on shipped inputs in contract units |
| [PR #48](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/48) | Incorporated into `TEST-QUALITY-001`: each shared-pipeline mesh producer uses the same winding oracle |
| [PR #49](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/49) | Incorporated: named actions require their own observed result in `MIG-VERIFY-001` |
| Owned-source warning-gate proposal | Incorporated: actual task/source ownership and uncached evidence in `ENG-STACK-001`; protected warning policy remains unchanged |
| Stacked-resource proposal | Incorporated: resolver order, earlier side effects, initial load/reload and repair evidence in `ENG-FW-001` |
| Streaming-discontinuity proposal | Incorporated: clock/consumer transitions, re-entry and callback-cost evidence in `LOW-RISK-001` |
| Local headless-worker proposal | Incorporated: baseline/delta and immutable-candidate completion/review evidence in `AI-COORD-002` and `AI-COORD-003` |
| Local complete-file repair | Incorporated: preserve the whole source and reconcile unexpected deletions under `OPS-DEL-002` |
| Two local foreign-freeze variants | Superseded: `GOV-FREEZE-001`, `CTX-SELF-001` and `CTX-ASSUME-001` already establish source trust and actual invocation continuity; tool identity does not automatically start a new invocation |
| [PR #5](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/5) | Already covered: current `TEST-DOMAIN-001` requires the actual live entry to call shipped production code |
| [PR #7](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/7), [PR #9](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/9) | Obsolete: local pack discovery and separate skill/pack roots were retired by the unified verified snapshot |
| [PR #10](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/10) | Already covered: accepted PR #13 and current `LOW-RISK-001`/`OBS-PRIV-001` retain its lifecycle and capture safeguards |

The three unaccepted measurement-specific IDs were consolidated into the
existing testing home. Their useful requirements survive without adding
three narrow rule definitions. Old release metadata and the 5.x loader
architecture were not applied. Original local proposal bytes and staged work
remain private and unchanged; only generic requirements, decisions and
provenance hashes are published here.

Run `python tools/check-proposals.py --require-resolved` from the repository
root to validate this register, canonical homes and archive hashes and reject
an unresolved queue. Ordinary validation allows explicitly pending entries.
The checker and source mutation tests establish structural integrity, not
proof that every future agent or product will comply with the rule.

## 2026-12 review of the private queued batch

A private batch of queued proposals (23 listed items plus 11 diff files,
written against 6.16.x) is reviewed against current `main` from 7.12.0 on.
The original text stays private; each entry records the SHA-256 of its exact
private bytes, the reviewed commit and the resolving version. Versions named
in the batch (6.16.5, 6.17.0, 6.17.1) are obsolete and were not reused.
Items numbered 12 and 13 are referenced by the batch but absent from it; they
have no recorded content and so no register entry. Rows are added as each
decision lands on `main`.

| Item | Disposition and canonical home |
|---|---|
| 2 (cross-OS determinism) | Incorporated in `ENG-REPRO-001` (7.19.0), with the proposed cross-reference in `TEST-DOMAIN-001`: the full proposed text was located in the proposing agent's report of 2026-10-21 |
| 5, 8, the unmerged-combination diff and an unlisted measurement-label diff | Incorporated in protected `DOC-SYNC-001` after explicit Human Director review (`GOV-CHANGE-001` step 6) |
| 7 (indivisible work units) | Already covered by `PERF-REASON-001`: measure the largest indivisible unit; yielding between units does not bound one unit |
| Unlisted combined-suite-after-rebase diff | Already covered by `VCS-INTEG-001` (validate the combined changes, verify the merged result) and `TEST-REGRESSION-001` (retest affected and full suites) |
| 18 (one project's CI workflow) | Rejected as law: project work, not a reusable rule (`GOV-RATCHET-001`, `GOV-EVOLVE-001`) |
| 12, 13 | Missing: referenced but absent from the batch; nothing to review |
| 9 | Incorporated in `VCS-INTEG-001` (not a new `VCS-GATE-001`): CI is not a merge barrier until required; name exact checks |
| 10 | Incorporated in `VCS-INTEG-001`: a stacked PR names and links its prerequisite |
| 11, 14 and the rebase-cutoff diff | Incorporated in `VCS-HISTORY-001`: squash retarget only under director authorization; confirm the cutoff is an ancestor |
| 2026-10-28 step-function note and its diff | Incorporated in `VCS-INTEG-001`: move every per-iteration action into the replacing step function |
| 16 | Incorporated in `SEC-SUPPLY-001` (pins resolve to their named tag) and `REL-HARDEN-001` (dry run before a release workflow merges) |
| 2026-10-28 release-proof note | Incorporated in `REL-HARDEN-001` (not a new `REL-PROOF-001`): independently downloaded copy must match |
| 1, 3 and the paired-layout diff | Incorporated in `TEST-DOMAIN-001`: field-order acceptance for paired layouts; GPU validation stated, skips stay open |
| 6, 15, 19, 20, 21 and their diffs | Incorporated in `TEST-DOMAIN-001`: shipped tick at the production timestep, refresh above/at tick and a hitch, multi-axis substeps, swept input range |
| 22 | Incorporated in `TEST-DOMAIN-001`: a rare-band threshold must be reachable in the measured distribution |
| 17, the live-version diff and an unlisted compatibility-axis diff | Incorporated in `TEST-REGRESSION-001`: live format versions for loadable fixtures; one fixture per compatibility axis |
| 4 and the parallel-schema diff | Incorporated in `AI-COORD-002`, without the proposed rebase step (it conflicted with `VCS-HISTORY-001` and `VCS-INTEG-001`) |
| 2026-10-28 byte-contract note | Incorporated in `AI-COORD-002`: freeze a shared byte-level contract in one reviewed note |
