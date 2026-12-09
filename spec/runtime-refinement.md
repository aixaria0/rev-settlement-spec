# Settlement runtime refinement — v0.6 spike
Pinned source c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.
Characterization of existing native implementation, not the proposed issuer.

## Source observations
- [RSpace soft checkpoint](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rspace/src/rspace.rs#L759-L795) snapshots hot-store and native overlay, checks base root, then restores both. Replay delegates to the same mechanism. Physical crash atomicity is not established.
- [Hard checkpoint](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rspace/src/rspace.rs#L652-L705) folds both components into a candidate root; publication is separate.
- [Deploy manager](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/src/runtime_manager.rs#L1028-L1077) rolls back unsuccessful evaluations. A false contract reply is not necessarily a failed evaluation. Outer errors require examination of callers.
- [Redeem](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/system_processes.rs#L3293-L3345) prechecks holding, transfers reserve funds, then debits. Returned debit refusal becomes a false reply. Reachability of such a refusal after successful transfer is unestablished.
- [Native transfer](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/native_state.rs#L3624-L3649) checks balance and destination overflow; self-transfer is a no-op. R'=R-a assumes distinct destination and actual outflow.

## Witnesses
The isolated fixture uses real native redemption with host-seeded holdings and
synthetic injected names; it bypasses normal genesis and admission. Four tests:
explicit soft revert of native and tuplespace changes; insufficient holding
refusal surviving successful evaluation/checkpoint/reset; self-redemption;
deliberately separated host transfer and refused debit. The last is a synthetic
negative control, NOT a reachable public deploy trace or exploit demonstration.

## Candidate abstraction
For valid Nat REV holdings, S is the sum of live holdings and R the reserve
balance; F=P=0 at completed atomic native settlement boundaries. Independently
committed pending effects in the proposed issuer require F/P to count economic
obligations at actual settlement, not receipt state. Preserve bound operation
identities. Permitted surplus-producing actions such as self-redemption require
backing inequality rather than exact margin equality. Define policy explicitly.

## Remaining gates
Actual deploy-manager failure/replay, concurrent reducer and distributed merge,
storage failure injection, genesis confinement, public issuer behavior, bounded
arithmetic and all reserve writers. No full refinement theorem or adoption
verdict is claimed. Test execution status is tracked in CI.

## Harness correction history

Run 48205374556 (2b8b7fc): three tests failed because the aggregate
ERTP reader deliberately refuses enumeration over a keyed-read history base.
Run 48206121817 (da45161): keyed holding observation fixed that issue; four
of five refinement tests passed, but actual redemption after a hard checkpoint
did not change balances. This fixture omitted the runtime reset that reinstalls
non-persisted system processes (runtime.rs L445-L463, rspace.rs L696-L700).
The corrected fixture resets to the checkpoint root, checks initial balances,
requires a positive contract reply, then checks the actual balance changes,
rollback of both layers, and restoration of the original root.
This explanation is a source-grounded harness hypothesis until the corrected
execution succeeds. No production defect or full refinement proof is inferred.
The aggregate-reader refusal regression remains in the test suite.
