# Git governance closure audit · December 2, 2026

**Verdict: open findings.** Canonical 6.29.0 was accepted, and the hosted repository enforced the intended branch and integration settings at inspection. Reported completion can still pass the record checker with publication omitted. A malformed effective-rule response can also pass the branch audit. Workstation rollout and independent acceptance have no verified evidence in this environment.

## Scope and observed state

Audited commit: 9903f2238a490742c8e479089d2cd264c43b0f41. Previous main: d40b7dc86b045426f9dc66785005e0e505bc6e58. Published proposal: 04c69a09637f03f7e7a21216a5d26e7cebac4f21. Accepted tree: bf4f25a86c66872ba444e905865358c37062c641. This assessment covers the Constitution repository and evidence available from the execution host. It makes no organization-wide deployment claim.

At audit start Git advertised main alone, and the open PR API returned zero. The active creation rule (27934004) includes all branches and excludes only main and staging. The main rule (25058442) restricts deletion and non-fast-forward changes, requires a PR with zero approvals, and requires strict validate from GitHub Actions app 15368. The live audit functions returned no errors using current public API inputs and the prior authenticated settings observations of two empty bypass lists and enabled automatic branch deletion. Those three observations were carried forward; the anonymous API redacts them. The accepted source passed validation and all 23 binding files matched the frozen commit.

[Original amendment diff](https://github.com/MrWizard94-Compile/Agents-Constitution/compare/d40b7dc86b045426f9dc66785005e0e505bc6e58...9903f2238a490742c8e479089d2cd264c43b0f41) · [Protected integration](https://github.com/MrWizard94-Compile/Agents-Constitution/pull/57) · [Pre-integration checks](https://github.com/MrWizard94-Compile/Agents-Constitution/actions/runs/46922789381) · [Accepted-main checks](https://github.com/MrWizard94-Compile/Agents-Constitution/actions/runs/46923077101)

## Findings and closure tests

1. **High · A durable publication can disappear from completion.** In the reproduction below, the requested scope explicitly includes publication. Removing the structured obligation yields a complete record without a commit, URL, inventory or open-PR observation. Stage 9 checks run only when its status is done. A free-text exception also leaves no structured distinction between an explicit Director suspension and an agent choosing N/A. Require an explicit durable-deliverable disposition, link exceptions to authority, and require closeout evidence through all applicable paths. Preserve genuinely conversational and explicitly suspended cases. Closure requires opposing fixtures for each disposition.
2. **High · Incomplete effective-rule evidence can pass.** On an allowed branch, a returned rule object with no type is treated as evidence that creation is unrestricted. Require a usable type for every returned rule before evaluating restrictions. Test missing, null and malformed types and unavailable evidence on both allowed and prohibited refs. Keep an actual empty list valid where appropriate.
3. **Evidence boundary · A consistent publication record does not establish remote correctness.** The workflow checker compares two supplied SHA strings, checks a GitHub-shaped URL and requires a nonempty list of path strings. It has no independent repository identity, fetched branch tip, baseline diff, or live PR observation to compare against. Duplicate or omitted paths and a different repository's syntactically valid URL can satisfy those checks. The guide calls for a human or agent to fetch and compare. The existing positive test uses a synthetic URL and changes Stage 9 on a fixture whose scope still says no publication. Require independently repeatable observations of the scoped repository, branch, tree, exact inventory and PR count. Test wrong repository, partial inventory and stale tips. Keep structural validity and live verification separately labeled.
4. **Compatibility · Stage 9 assumes every completed publication has a Git commit.** The checker demands a Git handoff object for every completed Stage 9. Its predecessor also covered non-Git distribution, release and deployment. A commit alone does not demonstrate a deployed outcome. Distinguish project Git publication from other authorized destination evidence and test both, including combined Git and deployment requirements.
5. **Versioning decision · 6.29.0 used a minor increment for binding changes.** The version policy assigns binding-contract or migration-path changes to a major release. The branch rename required a live migration, and previously valid completion records can now fail. The declarations agree numerically. The rationale for minor-version compatibility remains unresolved. Record a version-policy decision and a migration path for prior workflow records. Preserve historical tags and SHAs.
6. **Mirror rollout · No installed copy verified.** The declared Grok, Codex and Gemini mirror targets were absent on the execution host. The workstation and its private inventory were inaccessible. Capture each existing authorized installation's source SHA, version, manifest and file hashes against its intended accepted revision. Record inaccessible hosts individually. Installing new clients is outside scope.
7. **Independent acceptance and handoff · Still open.** The merge and CI are inspectable. No independent reviewer verdict or complete itemized prior Section 0 record was identified. The original recovery packet was local to the conversation. The prior handoff used mixed public and authenticated UI evidence instead of running both live CLI entry points with administrative visibility. A reviewer can rerun both read-only CLIs using existing access, retain the observation time and exit results, and attach an explicit decision including mirror limitations. Further project work remains suspended pending that review.

## Reproduce the two false passes

Run from a clean checkout of the audited SHA. These offline probes use the repository's own fixtures. An empty error list is a false pass in each case.

~~~python
import runpy

workflow = runpy.run_path("tests/test_workflow.py")
record = workflow["reviewed_proposal"]()
record["scope"] = "Produce and publish a durable assessment to the canonical repository"
print(workflow["CHECKER"].check(record, True))  # observed []

branch = runpy.run_path("tests/test_branch_policy.py")
repository, branches, detail, effective = branch["fixture"]()
effective["staging"] = [{}]
print(branch["POLICY"].audit(repository, branches, detail, effective))  # observed []
~~~

## Original acceptance criteria

| Criteria | Disposition at audited revision |
|---|---|
| 1 | Verified. Initial main was frozen and byte-checked. |
| 2–4 | Core rule homes, standing authority and exact handoff requirements are present. Operational enforcement is partial under findings 1, 3 and 4. |
| 5–9 | Verified for the canonical repository. Names, budget, live exclusions, retirement of the old active slot and conversational Director review are in place. Historical names and explicit negative probes have legitimate uses. |
| 10 | Verified for PR 57 closeout. A general successful record can omit the count under finding 1. |
| 11–12 | Verified for the observed integration and settings. Required checks passed, main protections remained active and both administrator views showed empty bypass lists. |
| 13–14 | Partial. Enforcement and tests changed; findings 1–4 identify missing negative paths or compatibility coverage. |
| 15–16 | Verified. Original CI passed all four OS/Python cohorts and aggregate validation. Local accepted-tree suite reported 172 tests, 171 passed and one Windows-specific skip. Source validation passed. |
| 17 | Version declarations and historical entries exist. Version classification remains open under finding 5. |
| 18–21 | Verified for the original amendment. Commit, staging publication, accepted main, required checks, final branch inventory and zero open PRs were observed. |
| 22 | Unverified outside the execution host. No installed target was available here. |
| 23 | Accepted Git history was preserved and local checkout was clean. Unmounted workstation state is outside the evidence boundary. |
| 24–25 | Partial. The exact canonical diff and CI results are remotely inspectable. Gate evidence, full rollout and independent acceptance remain open. |

## Verification and disposition

To repeat the audit, check out the audited SHA and run the two probes, then run python tools/check-frozen-load.py --sha with that exact SHA, python tools/validate-source.py, python -m unittest discover -s tests -v, and python tools/check-proposals.py. Run python tools/check-branch-policy.py and python tools/check-repository-ruleset.py with authenticated visibility. Query all open PRs and branch refs separately. Compare the two parent commits and tree of the accepted merge. Live observations are time-specific.

This report is an assessment deliverable. Publishing it records the findings. Changes to the failing validators, version policy, rollout and independent acceptance remain outstanding.

## Corrective amendment and Section 0 record

7.0.0 introduces the breaking schema migration described in references/workflow-record.md. The original observations above remain evidence about 6.29.0. Repeating the two probes against the new fixtures produces errors in both cases. The completed Git CLI path takes the repository and initial SHA from the invocation contract and obtains the current inventory, ancestry, tip and open PR evidence. Non-Git and combined deliveries require separate destination observations. A claimed exception is reviewable against its cited scope; software cannot authenticate the Director's intent from a self-authored JSON record.

| Section 0 item | Corrective source assessment |
|---|---|
| 1 | Source implementation complete. Overall operational closure remains open pending installed mirrors and independent review. |
| 2 | Git, Python and access to GitHub required for live verification. Missing evidence prevents Git completion. |
| 3–4 | Full local suite passed with one platform-specific skip. Negative fixtures exercise both reported false passes and drift in remote observations. |
| 5 | Template, migration guide, version, SOP, changelog and ledger updated together. |
| 6 | Only the independently supplied GitHub repository is contacted. No credentials are extracted. Remote inspection uses a disposable bare repository. |
| 7 | Remote verification performs one history fetch, checks ancestry, reads a NUL-delimited path diff, requests at most one open PR and rechecks the branch. Timeouts apply. |
| 8 | Existing Python and CI platform matrix retained. |
| 9 | One corrective source change on the existing staging history retains the audit. |
| 10 | Branch budget, protected validation and Director review channel preserved. |
| 11 | Regression commands and original pinned source are recorded above. CI, acceptance and workstation observations must be reported separately. |
| 12 | No third-party assets or dependencies added. |
| 13 | Single integrator. Independent acceptance belongs to the designated reviewer. |
| 14 | Git diff is the file manifest. Closure requires accepted-main CI, final refs, mirror integrity and reviewer disposition. |
| 15 | Self-audit below. |

- Verified the original frozen law and preserved the published report as the parent of corrective work.
- Ran the source validator, full local test suite, proposal register checks and targeted publication observations.
- Distinguished observed failures from limits of structural records, remote availability and unmounted clients.
- Independent acceptance and verification of workstation mirrors remain open until evidence from those parties exists.
