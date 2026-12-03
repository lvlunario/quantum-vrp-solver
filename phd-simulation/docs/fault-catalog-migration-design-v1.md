# Fault-catalog migration design v1 — December 3, 2026

Status: DESIGN_COMPLETE; implementation and migration PLANNED/UNEXECUTED.
Independent personal project, no institutional affiliation. No scientific
experiment or new evidence confirmation is claimed by this document.

## Scope and frozen source

Source commit: 1fdd96ff4fbd3652b43f5361944fc87255bb7897.
Source catalog: [metamorphic-fault-catalog-v1.json](metamorphic-fault-catalog-v1.json).
Keep that file and the November 25 result unchanged. The proposed destination is
a new v2 file, not an in-place rewrite. November 26's synthetic-only validator
must remain a synthetic fixture checker; do not silently broaden its identifiers.

The migration must separate three facts: the old catalog declared evidence,
the referenced bytes were resolved unchanged, and a particular assertion was
checked against those bytes. None means a scientific fault was executed now.

## Complete route map

“Insufficient layer” below means its output alone cannot establish the stated
claim. It does not mean that the layer can never reveal a symptom.

| ID | Class and precondition | Minimum detector | Insufficient layer and reason | Planned evidence assertion |
|---|---|---|---|---|
| MF01 | Precondition: every P01 demand is nonnegative | Transform precondition | Physical load result alone does not establish demand-domain validity | Find the specifically named negative-demand control; verify its negative coefficient, rejection and reason, not merely a total of two rejections |
| MF02 | Precondition: capacity is identical on both sides | Transform precondition | Two individually correct physical reports do not establish shared capacity | Find the changing-capacity control; verify unequal capacities and precondition rejection |
| MF03 | Cross-layer inference: P01 applies to physical load/overload, not fixed-slack equality | Auxiliary boundary | Physical monotonicity does not decide equality monotonicity | Locate concrete ordered pairs at fixed slack exhibiting each direction of equality transition; independently recompute their loads and equality flags |
| MF04 | Precondition: identical bijection applied to decision and demands | Transform precondition | Equal resulting loads on one pair can be accidental | Identify decision-only control, unequal mappings and rejection; independently recompute original and naive transformed loads |
| MF05 | Precondition: identical bijection applied to decision and demands | Transform precondition | A physical report does not certify demand-to-decision identity | Identify demand-only control separately from MF04, then verify mappings, rejection and material load change |
| MF06 | Precondition: map is a complete bijection | Transform precondition | A coincidentally preserved physical load does not prove bijectivity | No evidence permitted; retain prospective status and null reference |
| MF07 | Metric collapse: physical inequality and auxiliary equality remain distinct | Metric separation | One unnamed Boolean or success mass cannot establish both predicates | Independently recompute row categories from decisions/slack and fixture; reconcile category totals and both named denominators |
| MF08 | Cross-layer inference: P02 scope is physical paired relabeling only | Scope contract | Physical P02 does not establish QUBO or circuit-coordinate equivalence | No evidence permitted; retain prospective status and null reference |

MF01/MF02 use the November 18 file; MF03 November 19; MF04/MF05 November 24;
MF07 November 11. These are the catalog's existing references, not fresh
confirmations. Before implementation, inspect the exact retained field names.
If required witness information is absent, return INSUFFICIENT_EVIDENCE rather
than inferring it from a summary or silently rerunning an experiment.

## State machine and preservation

Proposed states for the six inherited references:
LEGACY_REFERENCE_DECLARED -> BYTES_VERIFIED -> CLAIM_VERIFIED_EXISTING_EVIDENCE.
Resolution failures terminate as MISSING_REFERENCE or DIGEST_MISMATCH.
A parseable but insufficient record terminates as INSUFFICIENT_EVIDENCE;
an assertion contradicted by retained data terminates as CLAIM_MISMATCH.
Schema failure terminates as INVALID_RECORD. Do not collapse these outcomes
into “mutant killed” or a single pass/fail total.

For MF06/MF08, the only allowed migration state is PROSPECTIVE_UNEXECUTED.
Adding a reference or changing that state is a migration error. Preserve each
full identifier, property, detector, old status and source reference in explicit
legacy fields. Include a separate migration timestamp; retain the original
experiment date unchanged. A new timestamp never denotes a new scientific run.

## Byte-resolution contract

1. Resolve only the four allowlisted paths under phd-simulation/results at the
   frozen source commit. No branch-relative URLs, arbitrary filesystem paths,
   traversal, symlinks or network locations supplied by catalog records.
2. Read raw bytes before parsing. Compare each Git blob identity to the frozen
   tree; record SHA-256 of those same bytes. Do not reserialize JSON first.
   Expected identities must come from the trusted source tree, not the record.
3. Reject missing files, invalid UTF-8, duplicate JSON keys and non-finite
   numeric literals. Bound input size to 1 MiB per evidence file.
4. Validate required witness types and exact field presence. Integer counters
   exclude Boolean and float substitutes. Empty collections cannot satisfy a
   required-witness condition through vacuous all().
5. Evaluate the claim-specific rule above. Keep diagnostics per route.
   A verified digest establishes byte identity, not scientific correctness.
6. Write a new migration report exclusively; no historical output overwrite.
   Publish v2 only if all six inherited references pass and both prospective
   routes remain unchanged. A failed migration produces diagnostics, no v2.

## Planned acceptance cases, not executed tests

Positive: immutable real catalog plus all four original evidence files; six
per-route historical confirmations and two prospective routes. Negative:
missing bytes, changed bytes with unchanged expected digest, altered expected
digest in an untrusted record, wrong control assigned to MF01/MF02, swapped
MF04/MF05 control identities, empty witnesses, duplicate IDs, changed detector,
Boolean counter, prospective promotion and changed auxiliary transition flags.

A critical adversarial case keeps summary counts plausible while corrupting a
witness. Byte verification must reject raw tampering; semantic checks must also
reject a separately trusted synthetic fixture with inconsistent witnesses.
This separates provenance tests from scientific interpretation tests.

No implementation, migration, fault execution, formulation pass, statevector,
search, shot, hardware job or baseline reservation occurred today. M01–M12
remain blocked by the existing protocol; no environment preflight was rerun.

## Research-value checkpoint and bounded next step

The purpose is an auditable claim-to-evidence map, not another performance
score. Stop schema expansion after implementing this bounded migration once.
Return to the calendar's classical-baseline theme by defining a solver-neutral
result contract: original decision, feasibility, original objective, runtime
scope and budget accounting. Compare classical and quantum-derived decisions
only under explicit matched reporting rules. Broader benchmarking remains
PLANNED/UNEXECUTED and quantum advantage is not established.

December 4: inspect witness layouts and implement only a read-only resolver
with synthetic missing/changed-byte controls. Do not migrate or run scientific
callbacks. Friday synthesis should decide whether this limited resolver is
enough to proceed toward the baseline interface.
