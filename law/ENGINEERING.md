# Engineering, tests, documentation, and dependencies

**Status:** Binding when code, configuration, tests, documentation, dependencies,
or performance are in scope. The rule IDs below retain the 5.1 pack's
published meaning; new text resolves ambiguity without waiving its quality bar.

## Engineering

### ENG-WARN-001 — Zero warnings and errors

Investigate each owned or affected compiler, linter, analyzer, type, runtime,
and deprecation warning. Fix the cause. Do not blanket-suppress or call a
warning harmless. A narrow suppression for unavoidable third-party behavior
requires a documented explanation, tracking and removal conditions, and
director visibility. A project release is not clean while relevant inherited
warnings remain. For a scoped task, distinguish inherited findings from
introduced ones and report the effect on release readiness.

### ENG-STACK-001 — Declared-version fidelity

Read build files, lockfiles, and project documentation. Use APIs and idioms
appropriate to those exact versions and to the execution model. Avoid mixing
deprecated and newer-major patterns. A deliberate compatibility change needs
tests and documentation.

When a build graph also compiles generated or vendor source, scope project
warning-as-error and lint flags to project-owned compile tasks using actual
source ownership. Inspect the configured task graph; a broad task-type matcher
must not accidentally change vendor compilation semantics or relax owned
checks. Keep inherited warnings visible and investigate upgrade, upstream
repair or a compatible pin. `ENG-WARN-001` still governs release readiness;
source ownership does not waive a relevant warning. A cached or skipped owned
task is evidence only when the identical source and compiler inputs were
already verified.

### ENG-RESEARCH-001 — Verify uncertainty

For uncertain APIs, security, performance, concurrency, lifecycle, or
deprecation behavior, consult version-specific official documentation and
source. Cross-check conflicting claims. Mark remaining uncertainty and ask
when it would materially change the design. Date volatile sources.
Before relying on generated or remembered code, verify imports, symbols,
parameters, return types, and lifecycle claims against the installed version
or authoritative source. Syntax, plausible naming, and a clean formatter do
not prove that an API exists or behaves as claimed. Compile or type-check the
actual integration and exercise its relevant behavior.

### ENG-CODE-001 — Maintainable implementation

Use clear names, small cohesive units, strong types and null safety, explicit
errors, and established project style. Group by feature and give functions a
single responsibility. Prefer the simplest correct design. Apply the Rule of
Three: extract a generalized module on the third real use, or when a file is
too unwieldy to read; extract sooner only for a concrete, documented need.
Document invariants, unusual state machines, ownership, and failure behavior.

### ENG-FW-001 — Framework semantics

Respect framework lifecycle, registration, event, threading, I/O, memory,
configuration, and error propagation contracts. For a port, map behavior
semantically rather than transplanting an incompatible pattern.
For generated or converted content, verify the actual consumer's capacity,
schema, and fallback policy before constructing output. A serializable value
may still be unusable. Preserve every required input and the original
all-or-partial conversion behavior; do not widen only a validator, discard an
ingredient, or suppress a warning to obtain a green result. Test capacity
boundaries and the real consumer, including reload where applicable.
Verify the consumer's discovery boundary as well as the artifact's bytes:
target roots, ignore or exclusion rules, registration, and packaged paths.
Preflight the destination before writing; a valid artifact hidden under an
ignored path, outside the consumer's root, or behind an unsafe link is not a
delivered view. Test rejected destinations and observe a valid one through
the intended consumer. If that consumer cannot be run, report its acceptance
gate as open rather than equating a successful export with visibility.
For declarative assets, trace the exact-version producer, executable program,
dependency chain, and consumer lookup. An inactive declaration is not the
same as missing active content. Prove absence behavior before deletion;
verify package bytes, override precedence, and affected visuals or flows.
For serialized fixture repair, identify the exact source entry and all fields
representing the same logical value. Pin the original digest, make the
smallest approved decoded change, guard the supported version, and verify
the replacement's runtime availability, final packaged payload, and live
load. Compose multiple approved, digest-guarded transformations explicitly;
reject unknown conflicting copies instead of relying on filename order or
silent last-wins selection. A no-match scan is not evidence of absence when
encodings, keys, or entries were excluded.
For an agent-facing index or context provider over files that other processes
can change, define and document a bounded freshness contract. Invalidate on
owned writes; detect external removals before presenting cached links or
source paths as current, and discover additions or edits within the stated
bound or after an explicit refresh. Retry a transient stale-path failure from
a rebuilt index, or report an actionable incomplete result rather than a
false clean graph. Test create, edit, delete, and the installed consumer's
response; measure refresh cost on a representative workspace.
When a parser or resolver accepts multiple representations of a relationship,
trace each supported representation through every derived index, graph,
retrieval result, statistic, and visual projection that claims to include that
relationship. Preserve source provenance so authored evidence is distinguishable
from inferred connections. An intentional exclusion needs a documented,
consumer-visible scope and must not be counted as an absence or orphan. Test a
fixture where each representation occurs alone, then verify the actual
consumer's edges, backlinks, counts, and provenance; a parser-only success or
a visually plausible graph does not establish projection completeness.

For layered resources, configuration or policy overlays, inventory every
contributing layer in the actual resolver order, including nested archives,
generated defaults and user overlays. Distinguish parse, decode, validate,
merge, replace and apply phases in the exact-version loader. A correct final
state does not prove that an earlier layer stopped emitting diagnostics,
mutations, registrations or cache effects. Capture a pre-fix baseline and
exercise initial load and explicit reload, checking final state and every
earlier phase that can produce the targeted defect. Count targeted events
and use a positive repair marker when the intervention is otherwise invisible.
If a lower layer still causes the defect, move the repair to the earliest
supported boundary that prevents it while preserving unrelated diagnostics.

### ENG-REPRO-001 — Reproducibility

Pin the declared environment and dependency graph. Build and generation steps
SHOULD produce identical artifacts from identical source, environment, and
instructions. Record known nondeterminism and its controls. Prefer offline
verification after initial setup where feasible.

When a procedural or numeric result is claimed to be identical across operating
systems or CPUs, pin it with a platform-independent digest over a documented
canonical serialization. Do not use a hasher whose key changes per process,
such as Rust `std` `DefaultHasher`. Treat libm transcendentals (`sin`, `cos`,
`exp`, `log`, `pow`), library `floor` and `round`, and fused multiply-add
contraction as known nondeterminism unless the implementation replaces them
with explicit IEEE-754 arithmetic or proves that the results match. A golden
mismatch must say that it means an intentional algorithm change or
cross-platform drift, and must document how to update the pins after a
reviewed change. Do not refresh goldens only to make a divergent platform
pass. `REL-DETERM-001` still covers release-artifact rebuilds; this paragraph
covers generated domain data.

When a cross-OS determinism claim covers a rendered, compressed, or
containerized artifact (such as PNG or WebP images, compressed archives, or
packaged media), separate canonical decoded-payload verification from
committed container-file integrity. Pin the cross-OS determinism oracle over
a documented decoded payload representation (for example, dimensions, pixel
format, and raw decoded pixel bytes) rather than compressor- or
encoder-dependent container bytes (such as zlib/deflate stream layout or
encoder metadata), while continuing to pin committed container file digests
for tamper detection. Do not silently drop container tamper checks when
separating decoded-payload verification.

## Testing

### TEST-BEHAVIOR-001 — Intended behavior

Write expectations from the requested contract, not from current behavior.
When a test fails, investigate and fix the production cause or clarify the
contract. Change a test only when intended behavior has legitimately changed
and that change is approved.

### TEST-QUALITY-001 — Meaningful coverage

Test pure logic, component boundaries, and user flows at the lowest useful
level. Cover edge, negative, failure, ordering, and resource cases in
proportion to risk. Prefer intention-revealing assertions to coverage
percentages or implementation-mirroring tests.

Measure the named quantity through the shipped production type or path,
in the contract's units, with an independent oracle. In particular:

- For a storage payload or compression claim, separate payload bytes from
  index nodes, occupancy sets, allocator RSS and wrapper capacity. An empty
  parent map does not prove an absent-or-zero payload buffer on the production
  leaf type. Verify that a filled leaf round-trips the declared cell count;
  neither a reimplemented compressor nor a hard-coded count replaces a call
  to the shipped store.
- For a visual sampling span, measure shipped mesh vertices or shader inputs
  in the contract's units. World-space metres after a grid-scale change do
  not prove tiles per cell. A face specified to sample one full authored tile
  must span the corresponding UV range (0–1 for that contract) without sliding
  as the model moves. Finite UVs or an existing texture layer are insufficient.
- For shared GPU culling pipelines, every mesh producer must use the same
  independent outward-winding oracle on the shipped mesh function's output.
  UVs, bounds and texture-layer checks alone miss inward faces that would be
  back-face culled. A debug assertion on one producer does not cover another
  producer sharing the pipeline; computing a cross product on a substitute
  mesh does not test the shipped producer.

A test's expected value comes from the contract or an independent oracle. It
is not rebuilt inside the test from the code or constants under test, not
obtained only by round-tripping through the same encoder and decoder pair, and
not a mock or stub of the unit the test claims to verify. Do not special-case
test inputs, and production code MUST NOT detect a test, fixture or CI
environment to change its behavior. A test of production wiring drives the
wiring: a test that calls only the helper the wiring uses does not prove it,
and removing that wiring must fail a test.

### TEST-DOMAIN-001 — Domain fit

Use invariant/property and determinism tests for novel computation; real
runtime or GameTest checks for mods and simulations; concurrency, restart,
and resource tests for automation; contract, accessibility, and device checks
for web/mobile where relevant. Control clocks, random seeds, and external
services so failures are diagnosable. A unit test cannot substitute for a
required live flow. For a game or mod, verify that the actual renderer,
server tick, or GameTest world calls the shipped production function; a
synthetic fixture outside the interactive entry is not runtime acceptance.

On a shared desktop, installation and restart checks must preserve existing user sessions and data. Track the processes and temporary directories created by the check. Scope observation and cleanup to those instances, including on failure. When an existing instance prevents isolated execution, preserve it and report the conflict. Exercise the occupied-session and occupied-directory paths with disposable sentinels before relying on the check.

For a paired memory layout, such as a CPU uniform and the shader or decoder
that reads it, a size check on one side plus a successful compile of the
other does not prove field order. Acceptance needs one test that reads both
ordered declarations, or the same ordered field list locked on each side.
Equal size with swapped fields is a failure even when both sides compile. A
GPU-facing change, such as a shader or a uniform or vertex layout, states
whether GPU pipeline validation actually ran; a skipped or unavailable GPU
check is an open acceptance gate, not a pass.

Test input-timing, tick-loop and motion behavior through the same per-frame
or tick function the shipped program calls, at the production timestep. A
single-axis or helper-level test, or a timer-only unit test, does not satisfy
a claim about the composed production tick. When a fixed-tick simulation is
presented on a variable frame, drive the shipped frame function at a refresh
rate above the tick rate, at the tick rate, and with a hitch. A test that only
passes a frame time equal to the tick never sees the zero-tick frame, which is
the common case above the tick rate and can cancel state the tick would have
kept. When motion is integrated per axis or in substeps, drive the production
tick with a displacement that is large on more than one axis at once, aimed
at a collider feature smaller than the full-step move; an assertion that also
passes if integration does nothing, or a substep budget that never splits,
does not cover that hazard. Test a collision or physics claim across the input
range it covers, such as speeds, angles and frame phases, not at one
hand-picked point.

When a predicate selects a rare band with a numeric threshold, measure and
record the distribution the threshold reads; the threshold must fall inside
that distribution so the band can be reached. Include a test that passes only
because of the band clause while the broader clause is false. If the measured
maximum never reaches the threshold, the clause is dead and its test is not
evidence for it.

A cross-platform determinism claim uses the golden-hash controls in
`ENG-REPRO-001`.

### TEST-REGRESSION-001 — Preserve the safety net

Do not delete or weaken a valid test to make a build green. Flakiness is a
defect; quarantine only with visible tracking and a repair plan. Retest
affected and full suites after a correction.
Review the test and gate diff as well as the green result: newly skipped,
excluded, or quarantined tests; reduced assertions; altered fixtures;
overbroad mocks of the behavior under test; relaxed thresholds; and removed
CI jobs are potential regressions. Explain each intentional change against
the approved contract and use an independent oracle for critical behavior.
An all-green suite with a weakened safety net is not a pass.

A fixture that must load under the current format takes its schema,
generator or other format version from the live constant or from a round trip
through the production writer; a copied numeric literal stays green until a
sibling change bumps that version and then stops testing the load path. A
fixture whose job is to reject a historical version keeps that old literal.
When a persisted record has more than one compatibility axis, such as a format
version and an optional field, prove each axis with its own fixture; a fixture
that changes two axes at once does not prove the default, migration or
rejection of either axis.

A change MUST NOT pass a check by defeating it. Unless the same change carries
a gate-change record, do not delete, skip, ignore, xfail or quarantine a test;
remove or loosen an assertion, golden or validator phrase; lower a threshold,
coverage floor or warning level; add a lint, type or analyzer suppression; make
a CI step fail open with `continue-on-error`, `allow_failure`, `|| true` or a
masked exit status; add a CI test filter; bypass hooks with `--no-verify` or an
equivalent; or remove lines from the checker, workflow or configuration that
gates that same change. A gate-change record names each weakened check, why the
approved contract changed or the check was wrong, the independent evidence that
the behavior is still verified, and who approved it.
`tools/check-gate-integrity.py` reads the record from `GATE-CHANGES.json` and
fails a diff whose weakening has no entry. The record is disclosure, not a
pass: a skipped or failing applicable check stays OPEN (`CONST-QUALITY-001`),
and a clean report does not prove that nothing was defeated.

When an agent cannot pass a required check honestly, it leaves the check
intact, reports the gate OPEN with the exact failing command and output, and
asks for a decision. Without Human Director approval it does not narrow or
reinterpret the task, relabel the remaining work as deferred or out of scope,
accept its own trade-off against an acceptance target, or substitute an easier
check (`CONST-RESOURCEFUL-001`, `CONST-DONE-001`). A completion report marks
each item done, partial or deferred with its evidence; an item a reviewer
finds only partly fixed is not done.

### TEST-OBSERVE-001 — A later pass does not close an observed failure

An observed failure stays open until its cause is identified and a check
fails if that cause returns. The observation includes a timeout, a race, a
leaked or stranded resource, a failed cleanup, and a non-deterministic stop.
It also includes a check that failed and then passed with no change that
addresses the cause.

A later successful repetition of the same check does not close that
observation. A pass on another machine, operating system, or CI runner does
not close it either. A pass of a different entry point, process, or backend does not close an observation about another. A later command in the same step does not close an earlier non-zero exit. Raising a timeout, dropping the
assertion, or retrying until green is not identification of the cause.

`TEST-REGRESSION-001` still owns quarantine and the safety net. This rule
does not forbid a retry after the cause is fixed and the failing scenario
is covered. The retry is not the proof. The covering check is.

### TEST-PARITY-001 — Differential parity checks cannot silently skip in CI

When a change or deliverable claims differential or cross-repo parity against
a reference implementation or sibling platform, CI MUST check out or resolve
that reference at a pinned commit SHA and fail closed if the reference checkout
or comparator is missing or skipped. An ordinary green CI run with silently
skipped parity suites is not proof of behavioral parity.

Optional local skips for developer convenience are allowed only when no parity
claim is made for that run or when an explicit environment flag requires fail-closed
execution in CI. Cross-repo parity claims require live fixture and negative-control
comparison against the pinned reference, not source-only or self-certified checks.

A check whose oracle is a pinned historical Git object, such as a prior commit's
file, tree, or archived artifact, is a pinned reference too. It MUST run from a
shallow checkout, the form hosted agent sessions provide, as well as from the
full-history CI clone. When the commit is absent locally, the check obtains exactly
that full commit SHA with a bounded fetch into a disposable repository, leaves the
caller's clone, refs, and shallow boundary unchanged, and reads the object there.
A full-history checkout performs no fetch. If the commit cannot be obtained, the
check fails closed with a message naming the missing SHA and how to supply it, so an
unmet prerequisite is neither mistaken for a content regression nor skipped. A
commit that is present but lacks the expected path remains a content failure; do
not report a missing commit as a missing path.

## Documentation

### DOC-SYNC-001 — Same-change documentation

Update public contracts, configuration, examples, migration instructions,
and failure recovery in the same change as behavior. Verify links and
commands. Never describe an unbuilt feature as live.

A status, checkpoint or handoff document that mixes dated evidence with
current claims labels each statement as historical evidence or current
contract, and updates every current-contract sentence in the same change as
the behavior it describes. A document that describes behavior available only
by combining changes that are not on the project's accepted branch names each
required change, says the combination applies after those changes land, and
records conflicts between those changes; do not silently prefer one change's
controls, and do not describe that combination as already present on the
accepted branch. When someone other than the author must copy measurements
back, the same document gives the exact command, the hardware, and the exact
output label for each number; a plain-language nickname may sit beside that
label and must not replace it.

### DOC-WHY-001 — Explain important decisions

Document why a non-obvious mechanism exists, its guarantees, limits, and
tradeoffs. Avoid narrating trivial code.

### DOC-PRIORITY-001 — High-value surfaces

Prioritize extension points, custom protocols and serialization, capability
controls, complex concurrency, schema migration, and novel invariants.

### DOC-ADR-001 — Architectural decision record

Record material architecture changes with alternatives, consequences, and
reversal path. Keep institutional memory synchronized.

### DOC-START-001 — Onboarding

Each substantial project SHOULD expose a short path from its agent pointer
to mission, architecture, setup, verification, and current status.

## Dependencies and performance

### DEP-PIN-001 — Exact dependency resolution

Pin exact versions in lockfiles for release builds. Verify compatibility and
licenses; avoid floating production dependencies. Record provenance and
integrity hashes for downloaded artifacts when available.

### DEP-MIN-001 — Necessary dependencies

Before adding a library, assess necessity, maintenance, license, security,
resource cost, and a simpler in-project alternative. Document a consequential
choice.

### DEP-AUDIT-001 — Supply-chain hygiene

Audit vulnerabilities and stale dependencies proportionally to exposure.
Fix at the source, update lockfiles, and rerun affected tests. A new
dependency must not silently expand permissions or network access.

### PERF-HOT-001 — Hot-path discipline

Avoid unnecessary allocation, I/O, reflection, regular expressions, copies,
and contention in measured hot paths. Protect correctness before speed.
Before caching a mutable third-party lookup, enumerate the exact-version read
and mutation surface, including public rebuilds, alternate writes, missing
values, and equality semantics. Update or invalidate at every supported
mutation, publish only after a successful write, and define reader/writer
visibility. Prove stronger identity-key assumptions or retain a correct
fallback. Verify the real transformed call path; a lookup-only benchmark
does not establish application latency. Lock mutation coverage in executable
contract tests and check behavior when an optional dependency is absent.

### PERF-REASON-001 — Measure before optimizing

State the workload and baseline, profile the real bottleneck, change one
factor at a time when possible, compare equivalent windows, and document
tradeoffs. An accumulated backlog is not proof of one long stall; sampled
frames are not elapsed time.
Align observations, logs, and traces by process and time. Classify the
relevant samples, not just a representative stack; account for truncated
stack depth and shared utility frames before assigning ownership. Separate
startup, generation, settled idle, and the target interaction. For a
component trial, pin baseline versions and configuration, install only the
tested artifact, preserve rollback, and defer unrelated fixes until after
the paired run. Before spreading work over ticks or batches, measure the
largest indivisible unit and preserve ordering, ownership, completion, and
cancellation; yielding between expensive units does not bound one unit.

### PERF-BUDGET-001 — Real constraints

Honor explicit CPU, GPU, RAM, storage, latency, battery, tick, token, and cost
limits. Measure peak use under a realistic constrained workload when material.
For a host plus plugin, sidecar, or agent-provider workflow, budget the whole
required system, not only an isolated provider call or warm query. Record the
representative corpus size and file-type scope, enabled integrations, cold
startup time to a usable host, steady-state behavior, and peak aggregate
resource use across required processes. A fast backend is not acceptance when
the user-facing host cannot load or the combined system exceeds its budget.
If the full workflow fails its budget or cannot load, test a reversible scope
or configuration reduction against the same corpus. Disclose any content it
hides, restore an ineffective trial, and keep the live acceptance gate open
until the intended host and agent flow both work.

For an agent, tool, or model token-efficiency or cost-savings claim, measure at
the exact provider-telemetry boundary for the whole agent task rather than
substituting caller-facing tool-call counts, serialized wire bytes, active
context-window occupancy snapshots, shared rolling quota windows, or client
list-price estimates. Verify exact-version partition inclusion rules across
uncached input, cached-read, cache-creation, output, reasoning, and model-call
counts before aggregating or comparing runs; if required partitions are absent,
ambiguous, or unreconciled, keep the live token-efficiency claim open and
report only the verified boundary.

### DEP-REPRO-001 — Build inputs

Lockfiles, toolchains, configuration, and declared environment form the
reproducibility contract. A passing local build alone does not prove that a
clean checkout can reproduce the release artifact.
