# Evidence byte resolver and weekly decision — December 4, 2026

Executed boundary: local read-only byte identity and strict JSON parsing.
Not executed: semantic claim verification, catalog migration or scientific callbacks.

Run: `python3 phd-simulation/src/verify_evidence_byte_resolver.py`.
Use an isolated copy without the dated result file; output creation is exclusive.
Python standard library only. Four evidence files must be present exactly as
retained at commit 1fdd96ff4fbd3652b43f5361944fc87255bb7897. Their trusted Git
blob identities are in evidence-byte-manifest-v1.json. The reader compares
raw-byte Git blob hashes and records SHA-256 before returning a parsed object.
It reads at most 1 MiB plus one overflow-detection byte, restricts paths to the
manifest, rejects symlinks, duplicate JSON keys, invalid UTF-8, nonfinite values
(including numeric overflow), and non-object documents.

All 15 checks passed: four retained files, seven synthetic byte/parser cases,
one size-limit case, and three filesystem/path cases. This is executed software
verification on retained synthetic-development data, not a new optimization
experiment. Sources, command, Python version, UTC timestamp, observed hashes and
per-check outcomes are retained in the dated JSON.

## Witness-layout inspection

| Route | Observed retained structure | Limit for future semantic migration |
|---|---|---|
| MF01/MF02 | P01 out_of_precondition_controls contain name, reason and rejected only | Actual negative coefficients and unequal capacities absent; stronger December 3 witness rule cannot be satisfied from these records alone |
| MF03 | Auxiliary rows contain x, y, slack, load_x/load_y and both equality flags; config and minimal_witnesses also exist | Layout inspected; mathematical recomputation not executed today |
| MF04/MF05 | P02 rejected_controls contain named one-sided mappings and original/naive loads | Original decision for each rejected control is not included in that control object; do not infer it from prose |
| MF07 | Application rows contain decision_bits, auxiliary_bits, slack, load, category and separate flags; config exists | Layout inspected, not semantically verified |
| MF06/MF08 | Prospective routes under the existing design | No status promotion authorized |

The old evidence remains historical evidence under its original claims.
A stronger future migration may return INSUFFICIENT_EVIDENCE without declaring
the earlier experiments false. Do not edit old JSON or invent omitted fields.

## Trust and implementation limits

The manifest is trusted configuration resolved through GitHub at a fixed commit,
not an expected digest provided by a catalog record. The reader does not fetch
network resources or authenticate a substituted manifest. Symlink checks assume
a quiescent local checkout; this is not protection against concurrent hostile
filesystem changes. The parser does not implement scientific witness schemas.
BYTES_VERIFIED therefore establishes identity and parseability only.

## Friday decision — SIMULATED NARRATIVE

A fictional internal review asks whether another metadata layer would advance
the scientific question. Decision: pause catalog migration with its missing
witnesses explicitly recorded. Do not relax its acceptance rules merely to
obtain a green status. No real meeting, institution or peer review is claimed.

Next active date December 7: define a solver-neutral classical result contract
for the existing three-load fixture. Require original decision, original
objective, physical feasibility, termination reason, work counters and precisely
scoped timing. Keep exact-oracle truth separate from budget-matched competitor
results. This is planned work; no performance comparison or advantage claim
exists. December 5–6 are rest days. The SDK pilot remains blocked and no fresh
environment observation was made.

Evidence: [raw checks](../results/2026-12-04-evidence-byte-resolver.json);
[reader](../src/evidence_byte_resolver.py);
[design](fault-catalog-migration-design-v1.md).
