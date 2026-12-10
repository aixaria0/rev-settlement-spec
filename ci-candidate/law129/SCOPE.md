# Law 129 — proposed in-place amendment (decision evidence only)

Upstream: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e
Issue: https://github.com/rhovision-org/rholo/issues/758
Qualified bucketed runtime: 7585b86083d7433ede9c944eaa21673a1621be1e
Formal evidence: 4678679511abd58ae75dc605314fe73615259dbd
Merge witness: d9e74b0245937df652e24da2ff550c2ed164a3da

The proposed patch targets the existing Amount.lean and Laws/Chunk09.lean
only. It retains number 129, the formal/mutant/falsifier names and provedModel
status. No new official law number or second official algebra module is added.
It replaces the built-in kind sum with a total cancellative conical commutative
monoid class and Nat instance, algebraic order and unique difference,
fixed-brand lift, and checked Nat boundary. The aggregate supply model is
explicitly abstract. A guard-free foreign-brand negative control is included.

Six existing or candidate Rust witnesses are named. The aggregate-cap test
is evidence that the mint cap prevents issuing beyond i64::MAX and that
deposit retains the supply bound; it is not a direct runtime test of a
deposit overflow on a reachable valid ledger. The latter is excluded by the
abstract invariant, conditional on the concrete projection. The exact
conformance bridge is open. Payment at-most-once and REV backing remain
separate obligations, not silently included in this law.

The proposed Amount module compiled locally under Lean 4.12.0; 18 printed
declaration dependencies contain only standard Lean axioms (no sorryAx).
The patch applied cleanly to copies of the two pinned upstream files.
The full Rchain.LawsMain build, declaration/anchor checks, emission, and
comparison to baseline are a separate next gate. The generated TSV and
Markdown have deliberately not been edited by hand. No maintainer decision,
production change, or final registry acceptance is claimed.
