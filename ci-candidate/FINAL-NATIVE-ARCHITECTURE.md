# #758 — REV boundary decision evidence (not a recorded decision)

Reference: https://github.com/rhovision-org/rholo/issues/758
Pinned upstream: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e
Last qualified optimization: da68b0dac7e0f590a9b77073aa376448f88654d4
CI: https://github.com/aixaria0/rev-settlement-spec/actions/runs/48542295896

The proposal names four native REV methods and explicitly keeps REV holdings
native. The qualified intermediate candidate admits those four plus four
REV-only support methods. The unchanged public object API requires the support
operations with the present representation and signatures:

| Object operation | Native dependency |
| --- | --- |
| makeEmptyPurse | makePurse |
| getCurrentAmount / getAmountOf | balance |
| deposit / receive facet | deposit |
| isLive | isLive |
| withdraw | revWithdraw |
| revFund / revRedeem | revFund / revRedeem |

The four support methods cannot simply be removed while preserving those object
operations and the existing native holding representation. This is a dependency
observation, not an impossibility theorem about alternative implementations.

## Options for maintainers

A. Retain eight explicitly REV-scoped methods. Keeps existing signatures and
native REV holdings; is closest to the measured candidate. Requires clarification
of the four-method wording in #758. Dispatch restriction alone is not removal of
legacy consensus code or non-REV leaf encodings.

B. Separate settlement and native holding support into different interfaces.
Four names on the settlement interface would not mean four native operations in
total. A new interface or privileged facet needs an explicit decision, authority
delivery design, and refinement evidence; not assumed here.

C. Keep only reserve settlement native and implement REV claims in Rholang.
This changes the proposed location of REV holdings and requires a separate
backing, atomicity, recovery, and concurrent merge argument. It is not the
same as #758's current native-REV-holdings proposal.

Recommendation for decision review: A as the provisional evidence candidate;
do not hide B's native operations under aliases or silently adopt C.
Do not change the official law register or mainnet genesis before a recorded
decision. No implementation of B or C is claimed.

## Acceptance still open

* Recorded maintainer choice about the native surface and representation.
* Removal of non-REV native consensus code and leaves (with corpus updates).
* Authority, serialization, committed-state and merge refinement.
* State growth characterization and multi-validator ERTP-specific tests.

The source inventory gate reports the actual method names and count from the
pinned code, and checks the current REV object dependency edges. It is not a
substitute for the runtime regression and conservation gates.
