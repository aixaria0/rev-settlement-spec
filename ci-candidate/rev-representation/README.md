# REV representation and authority contract — decision evidence

References: #758, draft #759 at d3d27d7892ff6c26710f1d34342431f37cc6cbfe,
Dan's comments 7625360996 and 7625372873, design 7176fdb.
No maintainer selection of design A or B has been recorded.

## Representation-independent observation

A logical snapshot is scoped to one genesis domain and one REV issuer.
The projection consists of native reserve R, external vault total E,
purse balances, payment records with explicit live/spent lifecycle,
and funding/redemption obligations in their economic phases. Amounts
are nonnegative and bounded by i64::MAX at the interface. Claim identity
and genesis identity are separate from the numerical amount.

An empty purse, an unknown holding, a zero-valued live payment and a
consumed payment are distinct states. A spent identity carries no
spendable claim. An observed outcome or a missing reply is not a
durable settlement fact. Each pending obligation is counted once.

| Logical quantity | A: native holdings | B: Rholang claims |
| --- | --- | --- |
| E, R | native vault state | native vault state |
| S | decoded native live holdings | decoded issuer-local live claims |
| F | outstanding funding obligations, if a split exists | outstanding funding obligations |
| P | outstanding redemption obligations, if a split exists | outstanding redemption obligations |
| Lifecycle | native holding lifecycle | issuer-local payment lifecycle |
| Authority | native settlement and confined support | native settlement and issuer-local holding policy |

This is a projection contract, not an encoding specification or migration
tool. A is closest to the original holding constraint. B changes that
constraint and needs separate approval. No physical key or new URN is
proposed. The two designs must satisfy the same logical observation at
the agreed committed boundary.

Let S = sum(purses) + sum(live payments), F = sum(settled but uncredited
funding), and P = sum(reserved but unpaid redemptions, including definitively
refused amounts awaiting restoration). Native total E + R is conserved in
the closed model. R >= S + F + P is the separate backing obligation.

## Authority contract

Authority is not inferred from a brand name, public identity, public
contract URI, or an observation. A holder's permitted action must be
specified separately from the state representation. No ordinary issuer
may mint REV. Native vault and reserve accounting remains governed by
existing authority constraints. A new grant mechanism, if required, must
be separately reviewed and approved; this document does not implement it.

| Actor / facet | Intended responsibility | Not an implied permission |
| --- | --- | --- |
| Issuer query facet | public brand, amount and liveness observation | mutation or settlement |
| Purse facet | operations on its own holding according to public ERTP contract | arbitrary reserve or vault access |
| Payment facet | designated transferable holding | general mint authority |
| Funder | authorized funding from own vault | debit of another vault |
| Settlement boundary | approved REV funding/redemption | general vault authority |
| Genesis installation | approved initial authority delivery | continuing public grant |

The table is normative for the proposed model, not a statement that the
present Rholo runtime already enforces this exact partition. In A, the
additional native support interface and delivery remain undecided. In B,
the separation of claim policy and reserve settlement remains undecided.
The current revWithdraw behavior cannot simply be assumed unchanged.

## Evidence and limitations

The existing model/authority.py and model/concurrent.py remain the
symbolic policy and interleaving models; no second implementation of
their transition systems is introduced. This package adds a read-only
logical snapshot validator and synthetic fixture checks, including
identity uniqueness, amounts, lifecycle, pending obligations and backing.
It does not inspect or decode real native leaves or RSpace state, execute
a real settlement, or establish authority confinement in Rholo.
It checks no cryptographic credentials and is not an authorization engine.

The next formal stage must prove preservation of the logical projection
under abstract transitions, and state the concrete simulation premise
explicitly. A runtime inhabitant of that premise is still outstanding.
The existing abstract Lean proofs are not proof of actual commit/recovery.

No official law, corpus, runtime, PR #759 or deployed state is changed.
