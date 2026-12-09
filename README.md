# REV Settlement Specification

Independent pre-genesis research into reserve settlement, issuer accounting and authority confinement. This repository is private, experimental and not an adopted Rholo design.

## Status

- Abstract integer accounting: Lean 4 specification and induction proof (check with CI).
- Bounded executable operation model: Python, standard library only, exhaustive reachable-state exploration and negative witnesses.
- Abstract genesis capability policy: Lean 4 confinement and attenuation model, executable negative controls; see [spec/authority.md](spec/authority.md).
- Abstract payment uniqueness and concurrent settlement: Lean lifecycle proofs, bounded interleavings and recovery representation checks; see [spec/concurrent.md](spec/concurrent.md).
- TLA+ recovery and contention model with explicit volatile replies and durable outcomes; see [spec/recovery-tla.md](spec/recovery-tla.md) and the CI TLC results.
- Pinned Rholo runtime source spike: [integration analysis](spec/runtime-integration.md) and isolated synthetic probe workflow (see CI for results).
- Pinned runtime refinement probes: [analysis](spec/runtime-refinement.md), [retained evidence](evidence/runtime-v0.6/README.md).
- Synthetic representation comparison: [initial differential harness](spec/independent-invention.md), not actual interoperability.
- Actual genesis bootstrap, complete runtime refinement, distributed merge/replay, actual independent-invention comparison and independent review remain open. See [research status](spec/research-status.md).

Read [spec/settlement.md](spec/settlement.md) for assumptions, the abstraction boundary and acceptance gates.

Run from repository root:

    python -m unittest discover -s tests -v
    python -m model.checker
    python -m model.authority
    python -m model.concurrent
    python -m experiment.compare
    lean formal/Settlement.lean
    lean formal/Authority.lean
    lean formal/Payment.lean

The Lean toolchain is pinned in lean-toolchain. The executable checker reports its finite bounds and does not constitute a proof of Rholo.

## Quantitative comparison (v0.12)

See the [TCB review and measured comparison](spec/tcb-review-v0.12.md) and [reproducible runtime evidence](evidence/tcb-v0.12/README.md). The seven paired Nat workloads matched; the synthetic prototype used 37.16% less common-workload Phlo. This is not full REV qualification or a measured reduction in total TCB.
