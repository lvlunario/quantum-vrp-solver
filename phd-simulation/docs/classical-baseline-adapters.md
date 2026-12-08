# Bounded classical adapters — 2026-12-08

Status: **EXECUTED DEVELOPMENT AUDIT**, partial implementation of
[classical result contract v1](classical-result-contract-v1.md).
Independent personal project, synthetic data only; no host institution.

## Reproduce

From phd-simulation, run `python src/verify_classical_baselines.py` with Python
standard library. The output path is reserved with exclusive creation before
any adapter invocation. Existing output is refused. For a new run, use a new
checkout and retain its separate artifact; never delete a retained result to
make a rerun appear original. A process crash can leave an empty reserved file;
crash recovery and incremental durable traces remain unimplemented.

Sources: [adapters](../src/classical_baselines.py) and
[audit](../src/verify_classical_baselines.py).
Evidence: [full output](../results/2026-12-08-classical-baselines.json).
The output records actual UTC timestamps, Python version, commands, source
hashes, canonical instance bytes as a JSON string, input/trace hashes,
complete score and construction traces, certificates and failure details.
JSON-pointer references are relative to the dated result document.

## Actual outcomes

Thirteen checks passed on one fixed synthetic development fixture:
demands [2,3,4], priorities [3,5,6], capacity 5. No quantum resources were used.

| Attempt | Termination | Incumbent | Proof |
|---|---|---|---|
| Complete enumeration | COMPLETED | [1,1,0], load 5, objective 6 | Eight distinct decisions independently certified; unique minimizer retained |
| Priority/demand greedy | COMPLETED | [1,1,0], load 5, objective 6 | NOT_ESTABLISHED |
| Enumeration capped at one | WORK_LIMIT | [0,0,0], objective 14 | NOT_ESTABLISHED |
| Failure injected on second score | ERROR | Earlier [0,0,0], objective 14 | NOT_ESTABLISHED |
| Returned overload control | COMPLETED | Null; candidate [1,1,1], load 9 retained | NOT_ESTABLISHED |
| Boolean-bit control | ERROR | Null; malformed raw decision retained | NOT_ESTABLISHED |

Greedy considers items 1,0,2 and rejects the last. Its verified original-objective
gap against the same-instance exhaustive certificate is zero. This does not
prove greedy generally optimal, supply held-out evidence or support a speedup.

Across the six adapter attempts: 14 scoring attempts, 12 completed scores,
15 capacity checks (including three greedy construction checks), three
construction items and five separate returned-candidate/incumbent validations.
Certificate verification recalculated eight rows separately. Direct malformed-
input checks and rejected certificate controls are not included in adapter
counters; their inputs and outcomes are retained separately.

The remaining checks cover missing timing, a changed-instance reference,
duplicate coverage, a contradictory objective, float/Boolean bit rejection,
and output collision refusal before callback invocation. No failed scientific
pilot was rerun. Injected errors are explicit development controls, outside
the M01–M12 mutation protocol.

## Implementation decisions and limitations

The older independent_feasibility.py source compares bit values by equality,
which admits float 0.0/1.0. Today's strict boundary uses exact integer type
checks and rejects both floats and Booleans. The historical helper and its
outputs are unchanged; tightening it and running its regressions is a separate
next task, not a claim of a repaired historical audit.

Solver time includes greedy sorting and construction; separate validation
time includes certificate construction/checking. Total spans instance loading
through validation. Source hashing, record assembly, serialization and writing
are explicitly excluded. Timings are descriptive only. Null timing in a
synthetic copied record remains null and fails measurement-availability checks.

This is a fixed-fixture adapter implementation, not a complete generic
result validator. TIME_LIMIT and generalized input handling are not implemented.
The gap helper consumes a certificate produced by the trusted local verifier;
it is not a safe import path for arbitrary externally supplied certificates.
A future reader must revalidate hashes, coverage, metrics and result structure
before comparing imported files. No independent-machine reproduction occurred.

Next: tighten the historical physical-checker bit boundary with regression
evidence, then design a read-only verifier for retained classical outputs.
Keep catalog migration paused for missing historical witnesses. The quantum
pilot remains blocked; the November 5 preflight is not a current observation.
