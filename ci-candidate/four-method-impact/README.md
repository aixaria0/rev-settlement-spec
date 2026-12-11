# #758 — cost of the direct four-method boundary

## Disposition

Decision evidence, not an approved change. Dan's [preference](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7625360996) is to go directly to four native methods, with the cost of a breaking change still unknown. He also [accepted the independent-invention experiment](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7625372873). Neither comment approves a change to the accepted oracle.

Baseline: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.
Draft #759: d3d27d7892ff6c26710f1d34342431f37cc6cbfe.

## Measured static footprint

Reproduce with `python3 ci-candidate/four-method-impact/inventory.py /path/to/rholo`.
The script scans Git objects, not the working tree. Counts are matching source
lines, not method calls, LOC to change, engineering hours, or distinct clients.
Generic method literals are restricted to four ERTP-specific files.
Evidence copies of the current draft are excluded.

| Category | Baseline files / lines | Draft files / lines |
| --- | ---: | ---: |
| Native ledger URN | 16 / 43 | 16 / 43 |
| PREFIX_ERTP | 13 / 28 | 13 / 28 |
| Four support method literals | 4 / 58 | 4 / 71 |
| Four settlement method literals | 3 / 18 | 3 / 20 |
| Direct matching Ledger sends in ERTP.rho | 10 | 6 |

The last count is restricted to direct literal sends with one of the eight names;
it excludes indirect sends through the shared backend. These overlapping counts
must not be added. See source-inventory.tsv for exact locations.
No production behavior, Phlo, live state, external client adoption or elapsed
implementation cost has been measured by this census.

## The actual breaking boundary

At draft ERTP.rho lines 1228, 1233, 1246 and 1254, the REV issuer uses
the native Ledger for purse creation, shared purse operations, payment
balance and liveness. The shared wrappers at lines 162 and 183 dispatch
balance and deposit via the supplied backend. The four named settlement
methods use native REV holding records, not merely vault balances.

| Support operation | Observable obligation that must survive |
| --- | --- |
| makePurse | A fresh empty purse can be created |
| balance | Empty, missing and live holdings retain their distinct semantics |
| deposit | A payment moves into an eligible purse at most once |
| isLive | The issuer can distinguish a live payment from a consumed one |

Simply refusing these methods is not a viable direct implementation.
revBrand currently returns identity; revFund, revRedeem and revWithdraw
have other settlement or holding effects. The four names with their current
signatures are not a complete implementation of the existing object API.
This is an interface/dependency observation, not an impossibility theorem
about all possible native interfaces.

## Choices to settle before implementation

A. Keep native REV holdings, replace the four support calls with a newly
defined private REV object/facet boundary. This might reduce the *public
URN* surface, but the support behavior and consensus state remain native.
It does not meet a claim of only four native semantic operations.
Requires an explicit authority-delivery and compatibility design.

B. Keep native reserve settlement only; implement REV purse/payment policy
as ordinary Rholang state, with a carefully specified settlement interface.
This makes the native boundary substantive, but changes #758's explicit
"REV's holdings stay native" requirement. It also requires a recorded
decision on settlement authority, backing, committed outcomes and recovery.
No representation is assumed approved, and no authority scheme is
implemented by this report.

C. Keep eight names as a conservative intermediate candidate. Already
measured, not Dan's preferred destination. This remains a reference
configuration, not a proposed final answer.

Recommendation: treat B as a design question for Dan, not an implicit
change to scope; if native holdings are non-negotiable, evaluate A and
describe the distinction between fewer public dispatch names and fewer
native semantics. No extra functionality should be hidden behind a renamed
method solely to satisfy a count.

## Breaking-change cost ledger

| Work package | Concrete observed impact | Acceptance boundary |
| --- | --- | --- |
| Object ABI | REV wrappers depend on all four support operations | Existing public replies, refusal semantics, brand identity and lifecycle witnesses retained |
| Native state | PREFIX_ERTP and its brand/holding representation still present | Decide which leaves remain; verify REV conservation and unaffected vault/PoS/fee behavior |
| Runtime tests | Latest upstream suite 18/26; six deferred-kind and two old REV native-mint tests fail | Reconcile tests with recorded semantics; no ignored or deleted security obligations |
| Law 39 | Existing protocol catalog probes native makeKit; candidate refuses it | Approved catalog change from Lean source and actual runtime reply conformance |
| Law 129 | Existing witnesses include six deferred-kind tests; separately built proposal available | Recorded amendment, emitted artifacts and concrete witness map |
| Formal gate | 442/448 registered witnesses pass; 21/22 corpus consumers pass | All approved witnesses and corpora execute successfully |
| Genesis and state compatibility | Decision record #735 historically says no chain had run PREFIX_ERTP; genesis contract changes consensus-visible state | Confirm actual current deployed-state inventory and launch constraints; no assumption of migration-free live networks |
| Consumer compatibility | No external client census in this repository scan | Check Oros/CapTP-facing usage and any direct native consumers; distinguish public object API from internal URN |
| Independent invention | Accepted research obligation, not performed | One issuer-parametric exchange against distinct implementations; explicit trust and transport assumptions |

The eight runtime failures and six witness failures overlap; they are not
14 independent defects. The combined formal failure propagates the Rust half.
No failing oracle is changed in this work package. The previous proposal's
Law 129 build and emission are separate evidence, not adoption.

## Measurements still needed

- Confirm deployment history and direct external consumers with maintainers.
- Once the REV representation/authority decision is recorded, build an
  isolated candidate and measure changed files, actual test and corpus
  deltas, genesis and replay compatibility, operation/growth Phlo and
  state footprint against the eight-method reference. Do not extrapolate
  the Nat bucket benchmark to REV.
- Check all existing and new REV conservation, authority/refusal and
  settlement/recovery obligations before integrated qualification.
- Run the independent-invention exchange using independently implemented
  issuer backends, not two wrappers around the same state machine.

No engineering-hour estimate is defensible from a lexical inventory.
No deployment, upstream code change, law amendment or full qualification
is claimed here.

## Sources

- [Issue #758](https://github.com/rhovision-org/rholo/issues/758)
- [Pinned candidate contract](https://github.com/rhovision-org/rholo/blob/d3d27d7892ff6c26710f1d34342431f37cc6cbfe/casper/src/genesis/resources/ERTP.rho)
- [Pinned native dispatch](https://github.com/rhovision-org/rholo/blob/d3d27d7892ff6c26710f1d34342431f37cc6cbfe/rholang/src/system_processes.rs)
- [Decision record 735](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/docs/src/contributor/decision-record-735.md)
- [Runtime CI](https://github.com/rhovision-org/rholo/actions/runs/48569204878)
- [Formal CI](https://github.com/rhovision-org/rholo/actions/runs/48569204904)
- [Prior evidence](../evidence/README.md) and [architectural review](../review/ARCHITECTURAL-REVIEW.md)
