# Integrated candidate reconstruction — 2026-12-10

PASS: eight patches applied in sequence to a disposable archive of upstream
c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e. Generated sibling merge fixture
using the committed builder. The source worktree was not modified.

| File | SHA-256 (matches prior CI evidence) |
| --- | --- |
| casper/src/genesis/resources/ERTP.rho | b5fff535f6641a1a41ca412bd4b122935d052f5cc9236cd0417520ca1af5939c |
| casper/tests/ertp_merge_758.rs | 6b422059f15b787015ad761c747d8bf2482fd649e756d00307f1d40ce43fff7e |
| spec/Rchain/Amount.lean | 83097dd23f03aaca31f5ae9057e3952bc13d64cf2903f56876930b1b52174d92 |
| spec/Rchain/Laws/Chunk09.lean | 31ac3946943b255a13ec10e147e58c6accca8b57fd495468fe2cca452d285cd6 |

All five generated register file hashes matched. All six proposed Law 129
Rust witness anchors resolve to function definitions in the assembled source.
This is patch/source identity and anchor verification, not a new integrated
runtime, corpus, or full upstream gate execution. The candidate is for decision
review only. See ARCHITECTURAL-REVIEW.md for the open obligations.
