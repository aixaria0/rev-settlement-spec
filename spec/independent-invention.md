# Independent-invention experiment — v0.7 initial differential harness

## Reference and question

[Rholo #758, point 4](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7529493654)
proposes one issuer-parametric exchange client, independently implemented issuers
and transport adapters, with the native and Rholang implementations under
the same external control.

[Oros value-games #5 experiment](https://github.com/Oros-AI/value-games/issues/5#issuecomment-7078245708)
reports an IC/OCapN purchase of one widget for 3 moola from a wallet of 10,
a second purchase refunded because stock is exhausted, then balances
wallet 7, closet 1 and proceeds 3 after a canister upgrade. That external
report also explicitly leaves cross-vat offer safety open. We reproduce
its business-level scenario, not its canister, transport or upgrade machinery.

## Two representations, one client

Materialized stores current balances and linear payment records.
Journal stores immutable event records and derives balances/live rights by
folding those records on reads. Each implements the same narrow methods
independently; neither imports the other. Both were authored in this research
project, so they are not independent invention by unrelated implementers.
The shared adapter represents purse facets and opaque payment handles at
a Python API boundary. It is not an actual OCapN transport, mint authority
proof or runtime object-capability boundary.

The client calls withdrawal, shop purchase and deposit without inspecting
ledger representation. Privileged initial minting is performed only by
the fixture. The shop requires a live payment of exactly its price and brand;
the honest synchronous shop transfers stock/proceeds or returns the original
live payment if sold out. Cross-issuer atomicity, arbitrary malicious objects,
distributed failure and offer safety are outside this exercise.

## Predefined bounds and evidence

Run python -m experiment.compare. Exhaust the ordered Cartesian grid:
initial money 0..10, stock 0..2, price 1..3, attempts 0..4, and optional
rehydration after every attempt. Compare complete observable traces and
terminal rehydration balances, with an independent arithmetic expectation
after each purchase. Both stores must also preserve a live right on
wrong-brand refusal, reject a second deposit, and retain spent state after
rehydration. Rehydration here is a trusted JSON snapshot roundtrip, not
a process crash, canister upgrade, storage fault or distributed replay.

The 990 matched cases and 2,970 matched observation points demonstrate
compatibility of the two synthetic representations within these bounds.
The trace digest is computed over deterministic ordered observations.
They do not establish that the native and proposed Rholang issuers
interoperate, nor quantify the reduction in trusted consensus code.

## Actual experiment gate — NOT OBSERVED

1. Freeze a single issuer-facing protocol including result/error semantics,
   amount math, payment identity and refusal behavior.
2. Supply real adapters to the current native-backed Rholo issuer and a
   separately implemented Rholang issuer; use equivalent initial state and
   capabilities. The latter implementation is not yet available in this study.
3. Add an independently implemented external issuer/transport such as the
   Oros IC/Loam example with explicit version and transport provenance.
4. Execute the unchanged common workload across the three systems; record
   complete outcomes, checkpoint/restart/upgrade behavior and any smallest
   distinguishing trace. Separate adapter failures from semantic mismatches.
5. Compare actual native trusted surface and consensus commitments separately
   from API compatibility; request independent reproduction.

Disposition: differential harness PASS within the synthetic domain.
Full Test of Independent Invention and real runtime interoperability remain open.

See the [Oros independent-issuer acceptance contract](oros-independent-issuer-witness.md) for a separate pinned escrow experiment and its evidence boundary.
