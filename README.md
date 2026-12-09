> **Read the complete research:** [HTML edition — v0.13](paper/REV-Settlement-Research.html) · [Download HTML](paper/REV-Settlement-Research.html?raw=true) · [Original Markdown manuscript](paper/REV-Settlement-Research.md). Download the HTML file and open it in a browser for the formatted, self-contained reading experience; evidence links point to the versioned research materials.

<div align="center">

<img src="assets/hero.svg" alt="REV Settlement Specification — v0.13, 13 research stages, 21 passing runtime tests, seven benchmark pairs" width="100%">

**v0.13 · 21/21 Runtime PASS · Model / Lean / TLC PASS · Research draft**

**Aria Fani · December 2026**

[Read the paper](paper/REV-Settlement-Research.md) · [Results](#quantitative-results) · [Evidence index](#research-roadmap-and-evidence) · [Reproduction](#reproduce-the-evidence) · [Limitations](#qualification-boundary)

</div>

> **Research status:** The 13-stage research program is complete within its defined experimental scope. The manuscript is ready for independent technical review, not peer reviewed. This research repository does not implement or qualify a production reserve-only REV system, and is not an adopted Rholo design.

## Research question

Can reserve-backed issuer accounting move from a dedicated native ledger into Rholang while preserving the relevant accounting, payment-lifecycle and recovery properties?

The study separates the amount algebra, the bounded interface, issuer accounting and native reserve settlement. It connects mathematical obligations to finite models, an experimental Nat issuer, deterministic runtime observations and measured costs. It does **not** treat tests of an abstraction as a proof of the complete deployed system.

**Primary publication:** [Reserve-Backed Issuers at the Native–Contract Boundary: Formal Models and Experimental Evidence in Rholo](paper/REV-Settlement-Research.md).

## Evidence architecture

<img src="assets/evidence-architecture.svg" alt="Formal proof, finite safety, and shared exchange lead to an isolated comparison of Native ERTP and Rholang Nat, then quantitative evidence" width="100%">

| Evidence layer | Verified result | Boundary |
|---|---|---|
| Formal induction | Three Lean files checked | Defined abstract transition systems |
| Finite state models | 52 / 2 / 144 Python states; 48 distinct TLC states | Finite bounds, not arbitrary network histories |
| Differential client | 990 cases; 2,970 matched observations | Two synthetic Python representations |
| Runtime | 21/21 tests; 16 paired replay roots in v0.10 | Pinned isolated Rholo runtime |
| Runtime comparison | Identical application trace across two issuers | Narrow synthetic Nat workload |
| Measurement | Seven paired runs, one excluded warm-up pair | One CI runner, debug build |
| Manuscript | 13-stage evidence synthesis | Independent review pending |

## Mathematical foundation

For a reserve-backed issuer, define the reserve **R**, spendable claims **S**, settled-but-uncredited funding **F**, and reserved-but-unpaid redemption **P**. The abstract safety condition is

```math
R \ge S + F + P,\qquad R,S,F,P \ge 0.
```

The models distinguish the accounting invariant from bounded amount-interface closure and distinguish durable outcomes from observations. Lean induction and finite state checks support the defined abstract obligations; the actual production refinement relation remains open.

[Accounting specification](spec/settlement.md) · [Payment lifecycle](spec/concurrent.md) · [Recovery model](spec/recovery-tla.md)

## Quantitative results

<img src="assets/benchmark.svg" alt="Native versus Rholang measured cost: Phlo 212283 versus 133398, common evaluation 668.189 versus 472.120 ms, total evaluation and checkpoint 1446.824 versus 718.405 ms, retained bytes 134807 versus 28964" width="100%">

All values are medians of seven measured pairs on the same Ubuntu 24.04 CI runner. Reduction is calculated relative to the native baseline. The full native-backed kit and deliberately narrower Rholang Nat prototype are **not feature-equivalent**; the comparison is of the specified workload, not language efficiency or general system throughput.

| Metric | Native ERTP | Rholang prototype | Reduction |
|---|---:|---:|---:|
| Installation Phlo | 224,011 | 40,282 | 82.02% |
| Common-workload Phlo | 212,283 | 133,398 | 37.16% |
| Purchase Phlo | 36,846 | 23,957 | 34.98% |
| Refund Phlo | 23,571 | 16,630 | 29.45% |
| Common evaluation (ms) | 668.189 | 472.120 | 29.34% |
| All evaluation (ms) | 1,195.216 | 565.430 | 52.69% |
| Checkpoint/reset (ms) | 252.609 | 152.824 | 39.50% |
| Evaluation + checkpoint/reset (ms) | 1,446.824 | 718.405 | 50.35% |
| Trace events | 901 | 482 | 46.50% |
| Final retained serialized bytes | 134,807 | 28,964 | 78.51% |
| Retained byte growth after setup | 19,868 | 7,458 | 62.46% |
| Final retained records | 138 | 51 | 63.04% |

Retained bytes include serialized contract bodies and history, not physical disk, current-root live size or peak RSS. Common workload includes setup, application terms, observations, retry and cleanup, but excludes factory/adapter installation. Wall-time medians need not sum to the median of the total.

<details>
<summary><b>Full measurement provenance and raw data</b></summary>

| Artifact | Reference |
|---|---|
| Runtime run | [48217515678](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678) |
| Runtime job | [148009053805](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678/job/148009053805) |
| Model / Lean / TLC | [48217515708](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515708) |
| Benchmark source | [f00f7a1e](https://github.com/aixaria0/rev-settlement-spec/tree/f00f7a1e692bb691e3f7ef5bebc2032d22f0b3ce) |
| Raw CI log (gzip) | [probe.log.gz](evidence/tcb-v0.12/probe.log.gz) |
| Seven pairs + warm-up | [summary.json](evidence/tcb-v0.12/summary.json) |
| Derived measurements | [derived.json](evidence/tcb-v0.12/derived.json) |
| Source inventory | [static.json](evidence/tcb-v0.12/static.json) |
| Integrity manifest | [SHA256SUMS](evidence/tcb-v0.12/SHA256SUMS) |
| Original CI artifact | [16243643847](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678/artifacts/16243643847) |
| Detailed methods / results | [TCB review](spec/tcb-review-v0.12.md) |

Artifact ZIP SHA-256 recorded at extraction:
`db7df3ec10a2beb24bd315cb17cec673c51f9dcf83db646658c9e547c2168f4b`.

The retained log and summaries permit reproduction even after GitHub's temporary artifact expires. The [synthetic Python benchmark](evidence/synthetic-performance-v0.12.md) is supplementary and is not pooled with runtime measurements.

</details>

## Identical observable exchange

Both actual issuer campaigns execute the same application workload with the same initial synthetic money and widget holdings. The second attempt is refunded when the shop is sold out. The consumed offers are checked after checkpoint/reset.

| Observation | Wallet | Closet | Proceeds | Stock |
|---|---:|---:|---:|---:|
| Initial | 10 | 0 | 0 | 1 |
| Bought | 7 | 1 | 3 | 0 |
| Sold out / refunded | 7 | 1 | 3 | 0 |
| Checkpoint / reset | 7 | 1 | 3 | 0 |

```text
common observations [wallet,closet,proceeds,stock]:
[[10,0,0,1], [7,1,3,0], [7,1,3,0], [7,1,3,0]]

Native ERTP == Rholang Nat  (observations within the tested workload)
```

The scenario follows the business-level [Oros value-games reference](https://github.com/Oros-AI/value-games/issues/5#issuecomment-7078245708). Oros/IC/OCapN itself was not executed here. This is not a three-runtime interoperability or independent-implementer certification.

[Experiment protocol](spec/actual-issuer-comparison.md) · [Common terms](runtime/comparison/) · [Retained comparison evidence](evidence/runtime-v0.11/)

## TCB interpretation

The pinned native dispatcher contains **23 named operations** overall. The conservative REV-specific design has eight named operations; the proposed reserve-only boundary has two settlement transitions.

```text
REV-specific named operations (design comparison)
Conservative   8  ████████
Reserve-only   2  ██
Conditional operation-count reduction: 75%
```

This projection is not a measured 75% reduction in total code, TCB, vulnerabilities or consensus risk. No upstream native code has been removed. Runtime, storage, metering, consensus, and application trust remain necessary.

[Static inventory](evidence/tcb-v0.12/static.json) · [Architectural analysis](spec/tcb-review-v0.12.md)

## Research roadmap and evidence

<div align="center">

**13 / 13 research stages documented** · Independent review remains open

</div>

| Stage | Research unit | Primary source | Evidence |
|:---:|---|---|---|
| 01 | Aggregate accounting | [Spec](spec/settlement.md) / [Lean](formal/Settlement.lean) | [52 states, 94 edges](evidence/bounded-v0.1.json) |
| 02 | Authority policy | [Spec](spec/authority.md) / [Lean](formal/Authority.lean) | [51 policy queries](evidence/authority-v0.2.json) |
| 03 | Payment uniqueness | [Spec](spec/concurrent.md) / [Lean](formal/Payment.lean) | [144 states, 1,080 edges](evidence/concurrent-v0.3.json) |
| 04 | Recovery | [TLA+ spec](spec/recovery-tla.md) | [48 distinct states, logs](evidence/tlc-v0.4/) |
| 05 | Runtime characterization | [Spec](spec/runtime-integration.md) | [4 tests and logs](evidence/runtime-v0.5/) |
| 06 | Native settlement | [Spec](spec/runtime-refinement.md) | [5 tests and logs](evidence/runtime-v0.6/) |
| 07 | Synthetic comparison | [Spec](spec/independent-invention.md) | [990 cases](evidence/independent-v0.7.json) |
| 08 | Rholang Nat issuer | [Spec](spec/rholang-prototype.md) | [3 tests and logs](evidence/runtime-v0.8/) |
| 09 | Lexical bootstrap | [Spec](spec/lexical-bootstrap.md) | [3 tests and logs](evidence/runtime-v0.9/) |
| 10 | Runtime refinement | [Spec](spec/issuer-runtime-refinement.md) | [5 tests; 16 replay root pairs](evidence/runtime-v0.10/) |
| 11 | Executable issuer comparison | [Spec](spec/actual-issuer-comparison.md) | [Matched business trace](evidence/runtime-v0.11/) |
| 12 | Quantitative TCB | [Spec](spec/tcb-review-v0.12.md) | [7 paired measurements](evidence/tcb-v0.12/) |
| 13 | Research synthesis | [Manuscript](paper/REV-Settlement-Research.md) | [Evidence baseline](https://github.com/aixaria0/rev-settlement-spec/tree/993f05fc75252b3cf564ad99cf95c1128b1bc589) |

<details>
<summary><b>Runtime and regression run ledger</b></summary>

| Run | Result | Evidence group |
|---|---|---|
| [48203657032](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48203657032) | PASS | Genesis characterization |
| [48206641177](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48206641177) | PASS | Native settlement |
| [48208622422](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48208622422) | PASS | Nat prototype |
| [48209558406](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48209558406) | PASS | Lexical bootstrap |
| [48210580317](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48210580317) | PASS | Issuer refinement |
| [48211658473](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48211658473) | FAIL | Initial comparison; test stack exhaustion |
| [48212312085](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48212312085) | PASS | Corrected issuer comparison |
| [48217515678](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678) | PASS | Final measured runtime baseline |
| [48217515708](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515708) | PASS | Model, Lean and TLC |

The statuses refer to historical evidence runs, not live badges for the README commit. Failure history is retained in the linked specifications. The final recorded runtime baseline contains 21 passed, zero failed, zero ignored, zero filtered tests; the model baseline contains 19 Python tests plus Lean and TLC jobs.

</details>

## Repository map

```text
formal/          Lean 4 formalizations
model/           Finite executable reference models
tla/             Recovery model and TLC verification harness
experiment/      Differential Python reference stores
runtime/         Isolated runtime research and measurement fixtures
tests/           Python regression tests
spec/            Specifications, assumptions and results
evidence/        Raw logs, summaries and source/integrity manifests
paper/           Research manuscript v0.13
assets/          Local documentation graphics
.github/         Reproducible CI workflows
```

## Reproduce the evidence

Start with the [pinned evidence snapshot](https://github.com/aixaria0/rev-settlement-spec/tree/993f05fc75252b3cf564ad99cf95c1128b1bc589). Existing evidence is sufficient to inspect reported results without a network deployment.

```bash
# Verify retained benchmark artifacts
(cd evidence/tcb-v0.12 && sha256sum -c SHA256SUMS)

# Run the existing reference-model checks
python -m unittest discover -s tests -v
python -m model.checker
python -m model.authority
python -m model.concurrent
python -m experiment.compare
```

The Lean toolchain is pinned in [lean-toolchain](lean-toolchain). The existing [verification workflow](.github/workflows/verify.yml) checks the Python and Lean models and the pinned TLC distribution. The [runtime workflow](.github/workflows/runtime-spike.yml) defines the isolated pinned-build test environment. Consult [reproduction notes](evidence/tcb-v0.12/README.md) for raw-log and summary verification. No live chain is needed.

## Qualification boundary

| Question | Status |
|---|---|
| Abstract accounting and payment obligations | Established within the defined models |
| Small Nat issuer and common workload | Verified in the pinned isolated runtime |
| Charged Phlo, wall time, retained serialized bytes | Measured for the chosen fixture |
| Actual reserve-only REV settlement and Casper genesis | Open |
| Full authority confinement and distributed merge refinement | Open |
| Feature-equivalent Set / CopyBag compatibility | Open |
| Contention scaling, production throughput, peak memory, physical disk | Not measured |
| Oros cross-runtime execution / independent replication | Open |
| External technical review / production adoption | Not completed |

No production safety, exploitability, security reduction or deployment claim follows from this package. For limitations and validity threats, see [the manuscript](paper/REV-Settlement-Research.md#7-threats-to-validity-and-open-obligations).

## License

Original research code, formal models, specifications, manuscript and documentation in this repository are offered under the [GNU Affero General Public License, version 3 (AGPL-3.0-only)](LICENSE). This choice follows the upstream Rholo license. Third-party material remains subject to its original terms and attribution; see the upstream references below. The license does not imply endorsement or production qualification.

## Citation and upstream context

> Aria Fani. *Reserve-Backed Issuers at the Native–Contract Boundary: Formal Models and Experimental Evidence in Rholo*. Public technical review manuscript, v0.13, December 2026.

- [Rholo #758 architecture discussion](https://github.com/rhovision-org/rholo/issues/758)
- [Dan Connolly's reserve decision sketch](https://gist.github.com/dckc/8ade78de0791a99f36acd17ce4408c34)
- [Agoric amount specification](https://github.com/Agoric/agoric-sdk/blob/bf1af1f7a8be4d5fb5c94c2a5f60cf9941af6516/packages/ERTP/spec/Amount.tla)
- [Pinned upstream Rholo source](https://github.com/rhovision-org/rholo/tree/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e)
- [Oros reference scenario](https://github.com/Oros-AI/value-games/issues/5#issuecomment-7078245708)

The upstream discussion informs the research; it does not constitute endorsement, coauthorship or approval.

---

<div align="center">

**Formal obligations. Executable witnesses. Measured evidence. Explicit limits.**

Public research repository · Manuscript v0.13 · December 2026

</div>
