# #758 decision spike — provisional native surface

The comparison candidate and its full regression suite remain unchanged.
The additional qualification applies a second patch only after that comparison.

| Operation group | Status in narrowing candidate |
| --- | --- |
| revBrand, revFund, revRedeem, revWithdraw | retained |
| makePurse, balance, deposit, isLive | retained only for REV object support |
| makeKit, mint, burn, generic withdraw, getAssetKind | refused at native dispatch |
| set/bag canonical operations | refused at native dispatch |
| public set, copyBag, copySet kit creation | named refusal |

This is an eight-method intermediate surface, not the four-method final proposal.
The four support methods are still required by the current native REV holding
representation. Their replacement or retention needs a recorded architectural
decision. No native leaf layout, vault semantics, consensus merge or fee changes
are made. Legacy dispatch bodies remain in the code, unreachable through the
narrowed candidate, pending the decision; this is not a code deletion claim.

The comparison suite retains and runs all tests. The narrower candidate deliberately
defers six existing set/bag behavior tests and two legacy direct native mint tests;
these are not silently counted as passes. The new named-refusal test covers all
three deferred kind spellings. Existing Nat and REV object tests are unchanged.
The native conservation witness remains a separate test on a complete store.
The full protocol corpus and Law Register are not qualified by this spike.
