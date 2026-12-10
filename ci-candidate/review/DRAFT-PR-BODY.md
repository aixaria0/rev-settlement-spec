# Decision evidence for #758: Nat issuer state in Rholang

Refs rhovision-org/rholo#758 (does not close the issue).

This is the bounded pre-genesis decision candidate requested in #758 and
Dan's invitation in comment 7575944138. It is not a request to merge before
the decision is recorded.

## What changed in the qualified candidate

- Nat kits maintain private Rholang state with an aggregate supply cap.
  The experimental 16-bucket payment maps reduce the measured growth cost.
- Genesis set/copyBag/copySet creation is refused by name.
- Native dispatch admits eight REV-scoped operations, including four support
  methods required by the current REV holding representation.
- A separate proposed in-place Law 129 amendment and generated register
  outputs have been built and checked in an isolated checkout.

## Evidence

- [Runtime Round 13](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48550687721):
  72 successful test executions (not distinct tests), 144 benchmark phase
  samples, 6,000 growth iterations and 24 points.
- [Abstract Lean](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48550687964):
  31 audited declarations, no sorryAx in the audited dependencies.
- [Sibling merge](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48555512421):
  two in-memory replicas, identical root and rejection set, one seven-unit credit.
- [Law emission](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48557669080):
  full imported library, 129 laws/189 entries, only row 129 changed, five
  byte-identical regenerated outputs.
- [Digest-verified evidence](https://github.com/aixaria0/rev-settlement-spec/tree/f46d3c32759ae7375ccf1d9a3fc0163b3d2ebdcb/ci-candidate/evidence).

At 1,000 issued payments, bucketed median Phlo is 15,339 (live) and
30,588 (spent), 74.42% and 73.42% below the monolithic Rholang candidate,
but 1.92x and 2.35x native. These are bounded fixtures.

## Non-claims / decision requested

The four-method native target, native code/leaf removal, concrete cross-layer
refinement, reserve-only authority delivery and live multi-validator
qualification remain open. Eight legacy tests are excluded in the narrowed
suite, not counted as passing. No vault, PoS, fee, BigInt, protobuf or CapTP
wire redesign is proposed. No official law change or deployment is authorized
by these results.

Please record the native-boundary choice and Agoric exception before any
implementation is treated as an accepted design. The separate Law 129
proposal is evidence for that decision, not an already adopted oracle.
