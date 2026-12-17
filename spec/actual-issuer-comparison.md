# Executable issuer comparison — v0.11

## Question and controls

Following [Rholo #758, point 4](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7529493654)
and the [Oros reference workload](https://github.com/Oros-AI/value-games/issues/5#issuecomment-7078245708),
compare the current native-backed Nat ERTP kit and the experimental Rholang-only
Nat kit under identical application terms on the pinned Rholo runtime.
The native contract comes from the hash-checked upstream checkout. Only its
signed registry publication is replaced with a local fixture output, using
exact anchored substitutions. Native ledger operations and kit/purse/payment
logic are unchanged. The prototype is the tested v0.8 implementation, with
separate export labels for the two synthetic brands. Neither path uses real
REV reserves or installs anything on an external chain.

Adapters expose open, mintInto, balance, withdraw, deposit and isLive.
The native adapter uses the real issuer/mint/purse methods; mintInto
composes mintPayment and deposit. The prototype adapter delegates to the
synthetic issuer and mint facets. Success payloads for mint and deposit
are deliberately opaque to the common workload, which requires a true
result and checks balances independently. No errors are normalized into
success. Setup mints only through fixture-held mint facets. This is not
a capability confinement proof for the adapters; the common test fixture
has access to initialization authority.

The same setup, purchase, observe, retry and observation-clear terms run
against both backends. Separate initializations construct equivalent money
and widget holdings. The controlled honest shop withdraws 3 from Alice's
wallet, then moves a widget and proceeds on available stock, or refunds
the original offer on exhausted stock. It neither accepts arbitrary
untrusted offers nor implements cross-vat offer safety.

## Acceptance criteria

| Step | Wallet | Closet | Proceeds | Stock |
|---|---:|---:|---:|---:|
| Initial | 10 | 0 | 0 | 1 |
| Bought | 7 | 1 | 3 | 0 |
| SoldOut/refunded | 7 | 1 | 3 | 0 |
| Checkpoint/reset | 7 | 1 | 3 | 0 |

Each purchase/refund must produce exactly one expected outcome. Both
offer identities must refuse a second deposit and report not-live after
checkpoint/reset. The test decodes actual observed balances and requires
both traces to match the independent expected sequence and each other.
Use hard checkpoint plus reset, not a physical node restart or upgrade.
State roots need not match across different internal representations.

## Limits and decision boundary

A passing run demonstrates one common workload across two actual ledger
implementations on one Rholo runtime; it is stronger than the synthetic
Python comparison but not interoperability across independent networks.
Both adapters and the prototype are authored within this project. The
native kit is existing upstream code, not the experimental representation.
The Oros IC/Loam/OCapN implementation has not been executed here. Different
runtime/transport, physical crash recovery, mixed-issuer exchange,
adversarial offer safety and actual two-operation REV settlement remain
open. No full API equivalence, authority qualification or adoption claim.
The runtime campaign must pass before any success claim is made.

Upstream pin: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.

## Harness correction

Initial CI run [48211658473](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48211658473)
compiled successfully but aborted the comparative test with stack overflow
(SIGABRT) before producing a comparison. This is not a semantic verdict.
Use the same 32 MiB test-thread and Tokio worker stacks as upstream
[casper/tests/ertp.rs](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/tests/ertp.rs#L387-L407),
for both campaigns. No workload or assertion is weakened. The corrected
run must still establish the complete expected observations.

See the [Oros independent-issuer acceptance contract](oros-independent-issuer-witness.md) for a separate pinned escrow experiment and its evidence boundary.
