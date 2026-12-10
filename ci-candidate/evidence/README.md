# ERTP #758 — final evidence index (decision candidate)

Upstream: `c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e`.
This is a review bundle, not a production acceptance or an approved Law 129.

## Primary sources

| Gate | Run | Artifact | Result |
| --- | --- | --- | --- |
| Runtime Round 13 | [48550687721](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48550687721) | [16409651387](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48550687721/artifacts/16409651387) | 72 passing test executions |
| Formal | [48550687964](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48550687964) | [16407143443](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48550687964/artifacts/16407143443) | 31 declaration audits |
| Sibling merge | [48555512421](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48555512421) | [16409328665](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48555512421/artifacts/16409328665) | two independent stores, same root |
| Proposed law | [48557669080](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48557669080) | [16413510468](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48557669080/artifacts/16413510468) | full imported library and five emissions |

All four archive byte hashes were verified against GitHub's SHA-256 digests;
ZIP integrity, six runtime patch hashes, five formal source hashes, the law
proposal hash, and the shared bucketed contract hash across runtime/merge
were checked. The generated register patch was applied to the pinned
baseline in a separate temporary directory; all five emitted hashes matched.
Original archives are retained locally (not committed here); CI URLs may
expire. The committed data are selected derived/retained evidence, not
complete job logs. See manifest.json for provenance and expiry dates.

## Measured boundary

Runtime Round 13: 72 successful test executions, not 72 distinct tests.
The narrowed suite filters eight legacy tests; it does not claim those passed
under the narrowed surface. Three benchmark variants, 144 phase samples;
six growth campaigns, 6,000 iterations and 24 checkpoints/measurement
points (including setup). Spent campaigns perform mint and deposit per cycle.

| At 1,000 issued | Median Phlo | Median eval ms | Retained serialized bytes |
| --- | ---: | ---: | ---: |
| Native live | 7,991 | 30.609 | 1,132,796 |
| Monolithic Rholang live | 59,975.5 | 265.844 | 1,119,201 |
| Bucketed live | 15,339 | 64.490 | 1,144,835 |
| Native spent | 13,030 | 53.578 | 1,132,436 |
| Monolithic Rholang spent | 115,057.5 | 488.411 | 1,119,369 |
| Bucketed spent | 30,588 | 138.476 | 1,143,578 |

Compared with the monolithic implementation, bucketed Phlo decreases
74.42% (live) and 73.42% (spent) at the measured boundary; relative to native
it remains 1.92x and 2.35x. Timings are this run's interval medians, not Round 12
timings, production throughput or a claim of bounded asymptotic cost.
The fixed buckets retain history and share a serialization cell. Storage
measurements count serialized keys/values, not RAM. See state-growth files.

The source inventory reports 23 dispatch arms, eight admitted REV-only
operations, 15 refused method names. This is a 65.22% admission reduction,
not native code deletion, native state-leaf migration, or a four-method TCB.
The four-method architecture and Agoric exception remain decision items.

## Proof and observed behavior

* Three sequential block roots agree between independent in-memory replay
  fixtures. This is pre-bucket qualification; the narrowed bucketed suite
  also passes the replay test, but no separate bucketed root list is claimed
  here unless recorded in its log.
* The sibling merge witness uses the same bucketed contract hash. Both
  stores converge to cb35afff241018010502fbb1381c425e7cdac8f533ee14cc5dcbd61099de0396
  and reject the left deposit; balances 0 and 7, payment no longer live.
* Formal declarations establish abstract algebra/accounting/payment laws
  and conditional refinement; the concrete committed-step projection,
  canonical encoding, authority and complete distributed refinement remain open.
* Law 129 is a decision-only replacement. 129 distinct laws and 189 entries;
  only row 129 differs. Five outputs reproduce byte-identically, checked by
  upstream emitter and hashes. No official register or branch is modified.

## Reproduction

Download the four archives by ID from the above runs, save as ID.zip, then
run `python3 ci-candidate/evidence/assemble.py /path/to/archives`.
The script checks each archive and source hashes and rebuilds the retained
evidence and generated-register patch. It does not contact the network.
The final integrated candidate and Draft PR still require architectural
review. No mainnet or testnet deployment is claimed.
