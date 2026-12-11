# #758 — direct four-method architecture: decision design

Status: research design, not accepted architecture. The upstream draft #759
remains unchanged. This work package follows the static impact census at
b2645617798a2c5e6bbbd593d212f2bb57f88668.

## 1. The decision that has to be made

[Issue #758](https://github.com/rhovision-org/rholo/issues/758) explicitly asks
for the four ledger methods revBrand, revFund, revRedeem and revWithdraw,
retains native REV holdings, and excludes new types, kinds, wire forms and
accessors. [Dan's reply](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7625360996)
prefers the direct route but leaves breaking-change cost open.
It does not resolve the meaning of "four" or change the holding constraint.

Use three distinct measures: (i) public native dispatch names, (ii) native
semantic operations, and (iii) native state/consensus code. Reducing one does
not prove a reduction in the others.

In the pinned draft d3d27d7892ff6c26710f1d34342431f37cc6cbfe, the existing
REV object API depends on four additional native behaviors. The four retained
methods with their existing signatures do not supply those behaviors.
This is an observation about current code, not a theorem that no alternative
four-method implementation could exist.

## 2. Consumer contract: preserve the observable behavior

The consumer is the issuer-parametric Oros exchange identified by Dan.
Ordinary Nat issuers remain local Rholang objects. REV remains a no-mint
issuer; getRevIssuer returns the existing (brand, issuer) pair, not a kit.
Public object method names, reply shapes, refusal semantics, amount bounds
and asset identity must remain stable except where a decision explicitly
changes them. No change to vaults, PoS, fees, protobuf, BigInt, CapTP wire,
or supported genesis kinds beyond the proposed Nat-only restriction.

| Public behavior | Present native dependency | Acceptance property |
| --- | --- | --- |
| getRevIssuer/getBrand | revBrand | stable brand within the same genesis domain |
| makeEmptyPurse | makePurse | empty purse is distinct from a nonexistent holding |
| getCurrentAmount/getAmountOf | balance | observation does not transfer value |
| deposit/receive facet | deposit | eligible payment consumed at most once; refusal preserves holdings |
| isLive | isLive | consumed payment does not become live again |
| revFund | revFund | successful funding credits only settled value |
| revRedeem | revRedeem | successful redemption debits exactly the settled value |
| withdraw | revWithdraw | moves value to a fresh payment without creating supply |

Existing signatures and reply formats must be checked against source and
tests before implementation; this table describes semantics, not a new ABI.
The genesis identity remains part of cross-domain asset identity.

## 3. Design A — native holdings and a private support interface

Public native ledger: the four names from #758.
Native REV holdings: retained.
Purse/payment support: explicitly native behind a separately specified,
confined interface. The issuer object receives only the support capability
needed for its public methods. Settlement and ordinary holding behavior
remain distinguishable. Do not overload a settlement method to disguise a
support operation.

This design preserves the native representation constraint but requires an
additional interface and an approved capability-delivery mechanism. It is
not a reduction to four native semantic operations. No new public accessor,
native binding, or genesis grant is asserted to exist today. The exact
interface and how authority is confined are separate decisions; a blessed
contract's publicly reproducible identity is not evidence of exclusive grant.

Acceptance: all eight semantic obligations above; only the agreed four
names publicly admitted; private support authority confined; deterministic
genesis, replay and merge; native supply and backing evidence; removal of
non-REV native leaves and dead generic algebra; review of consumer impacts.
A new interface needs the recorded Agoric exception, not just a rename.

## 4. Design B — reserve-only native settlement, issuer-local REV claims

Native reserve and the vault accounting boundary remain native. The
Rholang REV issuer maintains purse/payment claims, using a ledger whose
public object semantics match the consumer contract. No ordinary issuer
may mint REV. Funding and redemption are distinct from internal holding
transfers. The existing four names alone are not a specification of this
new boundary: in particular revWithdraw currently creates a native payment,
so its meaning must be resolved rather than silently preserved or redefined.

This design reduces native holding policy in substance, but changes the
explicit #758 requirement that REV holdings remain native. It is outside
the currently stated scope unless separately approved. Exact native
signatures and settlement authority delivery are deliberately unresolved.

For design review, retain the prior abstract model from spec/settlement.md:
R is the reserve; S is spendable claims; F and P are outstanding funding and
redemption obligations. Categories are disjoint and nonnegative. The
invariant is R >= S + F + P. The native vault total remains conserved.
An observed reply does not establish an effect in committed state; a
missing reply does not establish refusal. Establish a concrete projection
and durable outcome semantics before qualifying this representation.
These are requirements, not a runtime protocol or proof.

Acceptance: the eight object behaviors; separate settlement and claim
authority; no unbacked claims; at-most-once consumption; deterministic
committed outcomes and recovery; cross-layer projection over every
committed transition; no hidden native operations. Measure the actual
replacement ABI and Phlo, not the earlier Nat bucket result.

## 5. Reference C and the rejected shortcuts

C is the measured eight-method draft, retained as comparison evidence only.
It preserves native REV holdings and the current public object behavior,
subject to qualification, but does not satisfy the literal four-name target.

Reject: deleting support without replacing semantics; declaring the
four-name target complete while hiding support behind renamed operations;
using a value-moving settlement operation as a read without a specified
equivalence; weakening the official oracle to make CI green. None of these
settles the architecture.

## 6. Decision matrix

The machine-readable matrix records scope compatibility, not quality scores
or a verified implementation. A requires explicit additional-interface
approval. B requires an explicit representation change. Neither is a
drop-in four-method solution under every existing constraint.

Recommendation: if Dan's direct preference means four PUBLIC native
method names and native REV holdings stay mandatory, discuss A first.
If it means a genuine reduction to native settlement semantics, discuss B
and amend the scope explicitly. Do not assume that either interpretation
has been accepted. Retain C as a measured baseline, not the final design.

## 7. Qualification order and unresolved inputs

Before the next implementation stage, obtain a recorded answer about the
meaning of four, the REV representation, and permitted authority surface.
Confirm deployed-chain state and external direct-native consumers.
The prior static footprint is not a migration inventory or time estimate.

Then specify the representation and authority contract, discharge backing
and committed-step refinement obligations, implement in an isolated
candidate, measure compatibility and Phlo against C, and align Law 39,
Law 129, protocol corpora and witnesses only after the decision.
Keep all existing obligations visible; independent-invention remains a
separate experiment with genuinely distinct issuer implementations.

No new runtime tests, proof declarations, live migration or upstream
qualification are claimed by this design package.

## References

- [Pinned ERTP contract](https://github.com/rhovision-org/rholo/blob/d3d27d7892ff6c26710f1d34342431f37cc6cbfe/casper/src/genesis/resources/ERTP.rho#L1180-L1278)
- [Pinned native dispatcher](https://github.com/rhovision-org/rholo/blob/d3d27d7892ff6c26710f1d34342431f37cc6cbfe/rholang/src/system_processes.rs)
- [REV object semantics](https://github.com/rhovision-org/rholo/blob/d3d27d7892ff6c26710f1d34342431f37cc6cbfe/docs/src/node/ertp.md#rev-a-standard-brand)
- [Architecture policy](https://github.com/rhovision-org/rholo/blob/d3d27d7892ff6c26710f1d34342431f37cc6cbfe/AGENTS.md)
- [Impact census](../four-method-impact/README.md)
- [Settlement model](../../spec/settlement.md)
- [Existing proof scope](../FORMAL-REFINEMENT-SCOPE.md)
