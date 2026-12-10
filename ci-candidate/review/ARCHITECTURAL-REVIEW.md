# ERTP #758 — architecture review for decision

**Disposition: decision evidence only. NO-GO for merge or deployment.**

Pinned baseline: `c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e`.
Evidence bundle: `f46d3c32759ae7375ccf1d9a3fc0163b3d2ebdcb`.

## Decision context

[Issue #758](https://github.com/rhovision-org/rholo/issues/758) proposes
issuer-local Rholang state for non-REV, Nat-only genesis, four native REV
operations and an in-place Law 129 amendment. [Patrick's obligation
structure](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7550399258)
separates algebra, interface, supply/backing, settlement authority and
genesis capability delivery. [Dan's invitation](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7575944138)
permits building a PR for review; it does not record acceptance of the
architecture or the Agoric exception. The pinned AGENTS.md requires a
recorded decision before altering the oracle. The evidence candidate is
therefore deliberately not a merge request or a replacement for that decision.

## Boundary and evidence matrix

| Obligation | Evidence | Disposition |
| --- | --- | --- |
| Nat issuer-local state | object API regression, private state cell and payment buckets | qualified bounded candidate |
| Set/copyBag/copySet genesis refusal | named refusal gate; six legacy set/bag tests excluded from narrowed suite | qualified refusal, not future kit compatibility |
| Brand isolation and amount descriptions | cross-brand refusal, abstract fixed-brand lift, checked addition tests | model + tests; canonical serialization and authority correspondence open |
| Total supply cap | abstract reachable invariant and aggregate cap/burn test | model + bounded witness; complete projection and concurrent cap proof open |
| At-most-once payment | abstract linear lifecycle, zero-value test, sibling merge witness | bounded witness; all schedules and concrete refinement open |
| Native REV | conservation witness, object regressions, keyed isolation checks | existing representation retained; aggregate backing projection incomplete |
| Durable outcome vs observation | abstract redemption transitions, ordered replay/reset witness | not durable production settlement or cold recovery proof |
| Genesis capability delivery | existing capability boundary retained | new reserve-only grant not implemented or established |
| Native surface | 23 dispatch arms, eight admitted names | not four-method target; no deletion of old code or leaf formats |
| Performance | paired comparison, 144 samples; 6,000 growth cycles, 24 points | bounded measurement, not parity, production TPS or unbounded scaling |
| Law 129 | standalone proofs, full imported library build, five stable emissions | proposed model; requires recorded decision |
| Independent invention | unchanged local object interface | remote cross-ledger exchange experiment not performed here |
| Network | two independent in-memory stores, one competing-sibling scenario | no live multi-validator admission/finality or recovery claim |

## Recommended decision boundary

Keep the Nat Rholang issuer as the measured candidate. Keep the eight-method
REV-scoped boundary only as the conservative evidence implementation.
The four retained support operations are necessary for the current native REV
holding representation. Their elimination requires a separate representation
or API decision, not a relabeling exercise. Dan's
[reserve sketch discussion](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7535663411)
explicitly treats moving REV purse/payment state to Rholang as separable.
Do not silently substitute that design for issue #758.

The 16-bucket variant has materially lower Phlo than the monolithic variant
at 1,000 issued payments, but is still more expensive than native (1.92x live,
2.35x spent). It keeps a common serialization cell and accumulated history.
Small-workload cost, retention and a broader workload remain decision inputs.
No claim of reduced consensus TCB from dispatch admission alone.

## Decision blockers and acceptance

1. Record the Agoric exception and choose the native boundary; resolve whether
   four support methods remain or are removed in a separately scoped design.
2. If the target remains four methods with non-REV leaves removed, implement
   and qualify the missing code/leaf changes; update affected corpora and
   witnesses rather than counting filtered tests as passing.
3. Discharge concrete projection/authority/serialization/commit assumptions,
   including the aggregate backing and durable-outcome obligations. The
   separate payment, settlement and reserve models are not yet numbered laws.
4. Establish the remaining concurrent supply, durable settlement, and live
   network finality/recovery evidence at the agreed acceptance boundary.
5. Qualify the exact final integrated commit and all required upstream gates,
   including affected corpora and full witness census; then decide on merge.

The Law 129 proposal proves Nat inhabitation and the one-brand lift, algebraic
order and difference lemmas, interface checks and an abstract supply bound.
The generic class has the monoid qualifiers by construction; a separate
equivalence to an independently stated erights axiom system is not established.
The proposed cap witness is not a direct observed deposit-overflow refusal
from an otherwise valid reachable state. It shows the mint cap prevents the
condition; the latter depends on the concrete ledger projection.

## Reviewable sources

- [Evidence index](../evidence/README.md) and [manifest](../evidence/manifest.json)
- [Native decision options](../FINAL-NATIVE-ARCHITECTURE.md)
- [Formal obligations](../FORMAL-REFINEMENT-SCOPE.md)
- [Sibling merge scope](../merge/SCOPE.md)
- [Law proposal](../law129/SCOPE.md)
- [Growth scope](../STATE-GROWTH-SCOPE.md)

Historical scope notes describe earlier stage boundaries. The evidence index
and this review supersede them for current results; neither upgrades a bounded
witness into a proof. The earlier research v0.13 workload is distinct from
this pinned runtime comparison and its measurements must not be combined.
