# REV Settlement Specification

Independent pre-genesis research into reserve settlement, issuer accounting and authority confinement. This repository is private, experimental and not an adopted Rholo design.

## Status

- Abstract integer accounting: Lean 4 specification and induction proof (check with CI).
- Bounded executable operation model: Python, standard library only, exhaustive reachable-state exploration and negative witnesses.
- Genesis capability bootstrap, actual runtime refinement, distributed merge/replay and independent-invention experiment: open obligations, not established guarantees.

Read [spec/settlement.md](spec/settlement.md) for assumptions, the abstraction boundary and acceptance gates.

Run from repository root:

    python -m unittest discover -s tests -v
    python -m model.checker
    lean formal/Settlement.lean

The Lean toolchain is pinned in lean-toolchain. The executable checker reports its finite bounds and does not constitute a proof of Rholo.
