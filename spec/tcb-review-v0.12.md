# TCB review — v0.12 (documentary checkpoint)

## Evidence baseline

Research commit: 24186c7bdd98518d798eb982ff607e525cec1858.
Upstream reference: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.

[Runtime CI 48212312085](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48212312085), job 147991356287, completed successfully: 21 passed, zero failed, ignored or filtered. [Model CI 48212312091](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48212312091) also completed successfully.

The two issuer campaigns reported the identical observed trace (wallet, closet, proceeds, stock):

| Stage | Wallet | Closet | Proceeds | Stock |
|---|---:|---:|---:|---:|
| Initial | 10 | 0 | 0 | 1 |
| Purchase | 7 | 1 | 3 | 0 |
| Refund | 7 | 1 | 3 | 0 |
| Checkpoint/reset | 7 | 1 | 3 | 0 |

The earlier comparative run aborted before observation due to test-thread stack exhaustion; the successful run used the upstream test harness stack convention.

## Architectural assessment

The experiments support the limited proposition that a shared Nat asset workload can be implemented with either a native-backed ledger or Rholang state on the same runtime. Moving accounting policy into a contract does not eliminate that policy from the application trust boundary. General evaluation, storage, deterministic execution, metering, consensus and replay remain dependencies.

The proposed reserve-only boundary is a design hypothesis, not an implemented replacement. The previously reviewed source indicates eight named native operations relevant to the REV path versus two proposed reserve transitions. The arithmetic difference is 75% of that particular operation-name count, not 75% of code, TCB, vulnerabilities, storage, or execution cost. No removal has been demonstrated in a production build.

## Qualification gaps

- The prototype covers synthetic Nat assets, not all supported asset algebras or actual REV settlement.
- Actual genesis integration, distributed merge, physical crash consistency and independent review remain unqualified.
- Oros execution and cross-runtime transport interoperability were not observed.
- No new comparative phlo, CPU, storage or throughput measurements were collected in v0.12. Performance claims remain NOT MEASURED.
- The planned instrumentation was not executed. This checkpoint contains documentation only and does not change contracts, runtime code, workflows or acceptance conditions.

Disposition: verified architectural evidence retained; quantitative TCB qualification incomplete.
