# Classical result contract v1 — 2026-12-07

**DESIGN COMPLETE; adapters and acceptance checks PLANNED/UNEXECUTED.**
Independent personal research project. This is a local interface specification,
not a benchmark result, external standard or new scientific finding.

## Scope and evidence anchor

This contract reports original-space decisions on the synthetic development
fixture: demands [2,3,4], priorities [3,5,6], capacity 5. Coordinate order is
load 0, load 1, load 2; the historical integer index is x0+2*x1+4*x2.
No auxiliary bits enter physical scoring.

Read against immutable source snapshot
[bf128267](https://github.com/lvlunario/quantum-vrp-solver/tree/bf1282675d244444fdc651725ba5989f14d5acca/phd-simulation):
[src/verify_baseline_references.py](../src/verify_baseline_references.py) defines
the fixture and greedy tie rule; [baseline protocol](baseline-protocol-v1.md)
separates truth references from competitors. That frozen protocol contains its
original prospective status; actual October 19 execution and deviation are
recorded separately in the state and run ledger. Nothing here changes R15.

This specification is original project design. No new external literature claim
is made, no old result is re-executed, and no missing historical timing or work
counter is reconstructed. Contract implementation starts with new dated outputs.

## Record fields and types

Every executed attempt has one record, including failure and empty output.
Reject unknown schema versions. Required keys cannot silently default to zero.

| Field | Required content |
|---|---|
| schema_version | Integer 1, excluding Boolean |
| run_id, attempt_id | Nonempty unique identifiers; retries get new attempt IDs |
| instance | ID, full demands/priorities/capacity, coordinate order, synthetic provenance, canonical input SHA-256 |
| algorithm | Name, implementation SHA-256, configuration, deterministic flag; seed null only if no randomness |
| role | TRUTH_REFERENCE or DEVELOPMENT_BASELINE; no budget-matched role authorized in v1 |
| execution | EXECUTED; PLANNED records belong in plans, never result aggregates |
| termination | COMPLETED, WORK_LIMIT, TIME_LIMIT or ERROR; reason and error detail when applicable |
| candidate | Null or original decision array plus independently recomputed load, objective and physical_feasible |
| incumbent | Null or best independently validated feasible candidate encountered |
| optimality | NOT_ESTABLISHED or EXHAUSTIVE_ORIGINAL_SPACE; certificate reference required for latter |
| budget | Declared caps, units and enforcement points fixed before execution |
| work | attempted_candidates, scored_candidates, feasibility_checks, construction_items, validation_candidates |
| timing | Clock name, solver_seconds, validation_seconds, total_seconds and explicit exclusions |
| provenance | Actual UTC start/end, command, Python/dependencies, source and input hashes, retained trace path and hash |

Input numeric values are finite nonnegative integers for this version; capacity
is also nonnegative. Demand and priority arrays have equal positive length.
Decisions have exactly that length and contain integers 0 or 1 (not Booleans).
Hash the UTF-8 bytes of the instance payload serialized as JSON with sorted
keys, compact separators and allow_nan=false, without a trailing newline.
Exclude the digest field itself from that payload. Retain those canonical bytes
alongside the human-readable record. This removes serialization ambiguity.

Counters are nonnegative integers, never Boolean. Null means unavailable only
in descriptive historical imports, which are outside v1 acceptance. Measured
timings must be finite and nonnegative; missing measurements are null with a
reason, never fabricated zeros. A run with missing timings can be scientifically
scored but is ineligible for timing comparison.

## Independent scoring and selection

For an original binary decision x, recompute
D(x)=sum(d_i*x_i) and U(x)=sum(p_i*(1-x_i)). Physical feasibility is D(x)<=C.
The objective is MINIMIZE_UNSERVED_PRIORITY with exact integer arithmetic.
Never substitute penalized energy, a slack equality or solver-reported feasibility.

The candidate preserves the solver's returned decision, even when infeasible.
Malformed decisions fail validation; retain their raw representation in the
trace and set candidate null with a validation error. The incumbent is selected
only from independently scored feasible decisions. Minimize U; break equal-U
ties by the smallest integer index sum(x_i*2**i). If no feasible decision was
seen, incumbent is null. Do not repair an infeasible decision implicitly.

An incumbent's objective remains meaningful after WORK_LIMIT or TIME_LIMIT.
An ERROR may also retain an earlier validated incumbent, but never count the
attempt as a successful completed run. COMPLETED describes algorithm termination,
not feasibility or optimality. No incumbent does not prove infeasibility.
For this nonnegative-capacity fixture the all-zero vector is feasible by
construction; an infeasibility certificate would contradict the input model.

## Truth references, certificates and gaps

Exhaustive enumeration can establish optimality only with a complete trace of
all 2**n distinct original decisions, independent scoring, no missing/failed
rows, and all feasible minimizers retained in the certificate. A work-limited
enumeration has NOT_ESTABLISHED status even if its incumbent happens to match
an old optimum. Greedy termination never establishes optimality by itself.

A separate comparison may report incumbent_U-reference_U only when a verified
same-instance truth certificate and a feasible incumbent both exist. Otherwise
the gap is null with a reason. A negative gap is an integrity error. Matching
the reference on this fixture is descriptive and does not change the greedy
algorithm's proof status. Ratios, speedups and quantum-advantage claims are
outside scope.

## Work and timing boundaries

attempted_candidates increments before each full candidate scoring request,
including requests that fail. scored_candidates increments after successful
objective evaluation. feasibility_checks counts capacity evaluations.
construction_items counts items considered by a constructive heuristic.
validation_candidates counts separate post-solver checks. Repeated decisions
still consume work; unique coverage is a separate certificate property.

Exact enumeration records candidate-level work. Greedy records each visited
load as a construction item and each full returned candidate it scores.
These counters have different meanings: equal numbers are not equal compute.
Keep certificate construction and independent validation outside solver work
and report them separately; do not hide their costs from total time.

Use a monotonic clock for elapsed intervals and UTC only for chronology.
Solver time begins before algorithm-specific preparation (including sorting)
and ends at termination; independent validation has its own interval.
Total starts before input loading and ends after validation, before final
serialization. Report output-write time as excluded. No subtraction-based
speedup comparison is authorized. Fresh attempts must retain the exact
boundaries they actually implement.

## Bounded implementation handoff

Next step: standard-library adapters for exhaustive original-space enumeration
and priority/demand greedy, plus independent scoring on this one fixture.
Use the existing ratio ordering and ascending-index tie rule; demands here
are positive. General zero-demand handling requires an explicit extension.
No quantum callback, historical result overwrite or M01–M12 execution.

Before running, fix caps: enumeration at most eight candidate attempts;
greedy at most three construction items and one final scoring request.
Separate post-run validation may score each returned candidate once.
Certificate verification is separately counted. No timing ranking or holdout
claim. Retain all eight enumeration rows and greedy item decisions, including
rejections; refuse an existing result destination before solver invocation.

Acceptance scenarios remain **PLANNED/UNEXECUTED**:
1. Complete enumeration retains all eight unique decisions and all minimizers.
2. Greedy reports its construction trace without an optimality certificate.
3. Enumeration stopped after one candidate reports WORK_LIMIT and no proof.
4. An overloaded returned decision remains visible and cannot become incumbent.
5. A malformed decision is rejected without repair.
6. Injected scoring failure consumes an attempt and preserves earlier evidence.
7. Missing timing stays null and prevents timing comparison.
8. Changed instance identity prevents use of an unrelated truth certificate.

## SIMULATED NARRATIVE — Monday supervision decision

A fictional 35-minute discussion in the Norway personal-project setting
approved this separation of termination, feasibility and optimality. No real
supervisor, institution or collaborator participated. The Spain classical-
baseline role is reserved for a later budget-design milestone, not presented
as having reviewed this document. Catalog migration stays paused for missing
witnesses; R08 advances to interface design, not completed benchmarking.
