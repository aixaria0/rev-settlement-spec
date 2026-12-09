# Research status — initial evidence package

This package is exploratory, private and not an adoption recommendation.

| Work unit | Evidence | Status |
|---|---|---|
| Aggregate accounting | Lean induction, 52 states/94 edges, 3 mutants | Abstract PASS |
| Authority policy | Lean, 2 states/51 checks, 7 mutants | Conditional abstract PASS |
| Payment lifecycle | Lean, 144 states/1,080 edges, 7 mutants | Abstract PASS |
| Recovery | TLC 48 distinct states, 8 invariants, 5 mutants | Bounded PASS |
| Genesis | 4 synthetic probes on pinned Rholo | Narrow runtime PASS; actual installation open |
| Settlement | 5 pinned runtime probes | Narrow runtime PASS; full refinement open |
| Representation comparison | 990 workloads, 2,970 observation points | Synthetic PASS; actual comparison open |
| Independent review | Not requested | Open |

## Findings and limitations

The conservation proof assumes paired abstract effects and nonnegative state.
A real implementation must discharge those assumptions, including economic
pending obligations, identity binding, destination rules and all reserve writers.
The authority proof assumes no forge/export transition; the actual normalizer
copies unused environment entries, and runtime confinement remains unqualified.
Explicit soft rollback restores native and RSpace state in the measured fixture,
but contract refusal is not a deploy error. Self-redemption is not actual
outflow. A deliberately split host-side operation is not a public attack trace.
The runtime probes use a pinned upstream source revision and in-memory state,
not a live network or an implementation of the proposed two-operation design.
There is no proof of actual genesis capability delivery, full deploy/merge
refinement, physical crash consistency, or cross-runtime offer safety.

## Decision boundary

The private research package is suitable for scoped technical review of its
models and measured witnesses. Full architecture qualification remains blocked
on actual issuer implementation, source-level integration and runtime evidence,
real adapters, and independent reproduction. Do not conflate a positive initial
review comment with acceptance, nor open obligations with verified defects.

## v0.12 measurement update

21 isolated runtime tests pass, including the common Native ERTP / Rholang Nat workload. Seven paired measurements reproduce the same business trace. See [quantitative TCB review](tcb-review-v0.12.md) for exact cost and retained-data measurements, and [evidence](../evidence/tcb-v0.12/README.md). Actual REV integration, complete refinement, cross-runtime Oros execution and independent review remain open.
