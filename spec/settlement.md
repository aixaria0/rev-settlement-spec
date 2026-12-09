# Settlement refinement — v0.1 (research draft)

## Provenance

- [Rholo #758](https://github.com/rhovision-org/rholo/issues/758).
- [Reserve decision sketch](https://gist.github.com/dckc/8ade78de0791a99f36acd17ce4408c34).
- [Accounting and authority proposal](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7536192051).
- Source reference: Rholo c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.

## Abstract state and scope

R: native reserve. S: spendable purse balances plus live payment amounts.
F: settled but uncredited funding obligations. P: reserved but unpaid redemption
obligations. All are nonnegative mathematical integers. Categories are disjoint.
Define D = R - S - F - P. Safety requires D >= 0.

Initial state must satisfy safety. Each complete abstract transition preserves D:
fund increases R,F; credit moves F to S; reserve moves S to P;
pay decreases R,P; definitive refusal moves P to S. Guard every debit.
No pending claim may be counted twice. Zero amounts are allowed in the aggregate
proof; the bounded operation model uses positive amounts only.

The aggregate proof intentionally omits payer authorization, wallets, operation
identities, integer encoding and liveness. The finite executable model adds
a single external wallet, fixed one-use operation identities and terminal phases;
it checks exact conservation from zero margin. It does not model real payments,
multiple purses, network failures, arbitrary amounts or runtime capability semantics.

## Critical assumptions

The paired effects in each abstract transition are atomic **in the model**.
A real refinement must either show that they share a commit boundary or define
a recoverable representation and prove the abstraction map at every committed
state. Pending liabilities are economic obligations even if no explicit local
record has yet been written. Never infer non-settlement from a missing reply.
Unsolicited reserve transfers, refunds, fees, self-transfers, other vault writers
and external accounting are outside this initial transition set.

## Open gates

1. Native conservation: prove actual vault transfer authority and semantics, including
   destination restrictions, bounded arithmetic and all reserve writers.
2. Genesis authority: publicly derived signing identity is not an exclusive grant.
   Investigate deterministic, confined capability injection; no capability leakage
   through public facets, reflection, serialization or replay. No proof yet.
3. Runtime refinement: pin source; inspect actual native/tuplespace transaction,
   failure, merge, checkpoint and replay paths; establish a relation to this model.
4. Per-operation settlement: bind operation ID, payer, recipient, amount, purpose,
   and terminal outcome. Test interrupted transitions, lost replies and concurrency.
   Definitive refusal and unknown outcome are distinct.
5. Payment uniqueness: extend model to multiple purses and individual payments;
   prove non-resurrection after consumption.
6. Independent-invention comparison: identical client workload and controlled
   interfaces across independent implementations. Not yet performed.

No adoption, production readiness, vulnerability exploitability or external
review is claimed. The payout-first arithmetic is conditional on observing an
intermediate split state, not proof that the current Rholo runtime permits it.
