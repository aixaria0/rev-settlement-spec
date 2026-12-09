# Reserve-Backed Issuers at the Native–Contract Boundary: Formal Models and Experimental Evidence in Rholo

**Aria Fani** · Research draft v0.13 · 9 December 2026

**Status:** Private technical manuscript for review; not peer reviewed.  
**Evidence baseline:** [993f05fc](https://github.com/aixaria0/rev-settlement-spec/tree/993f05fc75252b3cf564ad99cf95c1128b1bc589)  
**Upstream runtime:** [Rholo c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e](https://github.com/rhovision-org/rholo/tree/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e)

## Abstract

This study asks whether reserve-backed asset accounting can move from a native ledger to an ordinary contract without losing essential accounting and payment-lifecycle guarantees. Motivated by the ERTP architecture discussion in Rholo, it separates the mathematical amount algebra, the bounded amount interface, the issuer ledger and native reserve settlement. We specify an aggregate backing invariant, formalize single-payment and settlement-outcome safety in Lean 4, and examine finite models in Python and TLA+. We then implement an isolated Rholang Nat issuer and compare its observable behavior with the current native-backed Nat issuer using a common exchange workload on a pinned Rholo runtime.

The evidence comprises three Lean formalizations, three finite Python safety models, a TLA+ recovery model, 990 bounded differential workload cases, and 21 passing runtime tests. In seven paired runtime measurements, both issuers produced identical purchase, refund and checkpoint/reset observations. Relative to the native-backed fixture, the smaller Rholang prototype used 37.16% less charged Phlo on the common workload, 29.34% less common evaluation wall time and 78.51% fewer final retained serialized key/value bytes. A source inventory identifies a possible reduction from eight REV-specific named native operations to two reserve transitions; this is a design projection, not a measured reduction in the whole trusted computing base.

The results establish a bounded feasibility witness, not production readiness. The experiment does not implement the proposed native REV reserve interface, qualify actual Casper genesis authority, demonstrate distributed merge refinement, or establish feature-equivalent performance or independent cross-runtime interoperability.

**Keywords:** ERTP; Rholang; reserve accounting; formal verification; payment lifecycle; differential testing; deterministic replay; trusted computing base.

## 1. Motivation and research questions

The discussion in [Rholo issue #758](https://github.com/rhovision-org/rholo/issues/758) concerns the relationship between issuer algebra, interface semantics and implementation. The [initial contribution](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7529493654) proposes separating conservation from algebraic closure, examining the native REV boundary, strengthening refinement evidence and applying a common client workload to different implementations. The [response on amount semantics](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7535172112) accepts the distinction between algebra, representability and ledger behavior. The [reserve decision sketch](https://gist.github.com/dckc/8ade78de0791a99f36acd17ce4408c34) motivates an alternative in which the native layer retains reserve settlement and the issuer implements purse and payment policy in Rholang.

Four questions structure the study:

1. What invariant distinguishes outstanding asset claims from reserve backing, and what does a complete settlement transition have to preserve?
2. Which assumptions about payment identity, terminal outcomes, authority and recovery must be discharged by a runtime implementation?
3. Can the same application workload produce equivalent observations on a native-backed and a contract-level Nat issuer?
4. What native responsibilities might be removed, and what costs are actually measured in the experimental comparison?

The study is organized as a chain of evidence rather than a single end-to-end proof. Abstract theorems, finite enumeration, runtime witnesses and measurements answer different questions. A positive result at one level does not establish the assumptions of the next.

## 2. Mathematical model

### 2.1 Algebra, interface and ledger

Let M = 2^63 - 1. The natural-number amount algebra has total addition over nonnegative integers. A bounded Nat interface represents values in [0, M], and addition is defined on pairs whose sum fits the representation; other pairs receive a refusal. A ledger has a different invariant: the sum of outstanding live holdings must stay within the issuer's supply bound. Amount descriptions need not be linear assets or distinct holdings.

Consequently, a bound on outstanding supply does not imply closure of addition on all representable amount descriptions. This separates three proof obligations:

- Abstract algebraic laws over the intended unbounded domain.
- Agreement of the checked interface with the algebra on its representable domain.
- Preservation of the ledger's supply and ownership invariants by authorized transitions.

The small prototype studies Nat only. No equivalence result is asserted for Set or CopyBag amounts. The upstream discussion relates this distinction to [Agoric's amount specification](https://github.com/Agoric/agoric-sdk/blob/bf1af1f7a8be4d5fb5c94c2a5f60cf9941af6516/packages/ERTP/spec/Amount.tla).

### 2.2 Aggregate backing

Define four disjoint nonnegative quantities:

| Symbol | Meaning |
|---|---|
| R | Native reserve balance |
| S | Spendable purse balances plus live payment amounts |
| F | Settled but uncredited funding obligations |
| P | Reserved but unpaid redemption obligations |

Let the backing margin be D = R - (S + F + P). Safety requires D >= 0 and nonnegativity of the individual quantities. Pending liabilities are economic obligations, not merely the presence of a reply in a local process. A settled payout extinguishes its corresponding economic obligation even when the caller has not yet observed its result.

The reference model defines complete, guarded effects for funding, crediting, reserving, payout and definitive refusal/restoration. Each complete abstract effect preserves the margin. Surplus-producing effects, fees and other reserve writers require explicit additional modeling; exact conservation of D is not asserted for arbitrary real-world actions.

In [Settlement.lean](../formal/Settlement.lean), induction establishes margin preservation and safety for reachable states from safe initial conditions. The result concerns mathematical integer quantities and the defined transition relation. It assumes that the implementation refines those effects; it does not establish the atomicity of native and contract operations or the completeness of the accounting categories in production.

### 2.3 Payment and recovery semantics

The abstract payment lifecycle is fresh, live and spent. Only a live payment can produce a successful credit. In [Payment.lean](../formal/Payment.lean), at-most-one credit and absorption of spent state are established for arbitrary-length abstract histories of a fixed identity. The corresponding redemption model separates terminal paid and definitively refused outcomes and proves that successful payout and restoration cannot both occur for one modeled identity.

The TLA+ submodel makes the distinction between a durable outcome and a volatile observation explicit. A missing reply is not evidence of refusal. Its recovery properties rely on durable outcome accounting and complete abstract commit boundaries. Those are assumptions about the transition system, not proven physical storage properties.

### 2.4 Authority and refinement boundary

[Authority.lean](../formal/Authority.lean) studies a symbolic possession policy with a trusted initialization step, limited authority and public observation. Its confinement theorem is conditional on the modeled absence of forgery and leakage. This does not imply real-runtime noninterference or admission soundness.

For the candidate architecture, authority confinement, native transfer correctness, issuer authorization, deterministic installation and the preservation of accounting obligations are separate acceptance obligations. A reserve bound alone cannot prove issuer solvency. Neither the formal policy nor the experiments establish an actual native reserve grant.

The production refinement relation would have to connect all relevant committed runtime states to the abstract accounting and identity model. The present research establishes observations at selected evaluation and checkpoint boundaries, not a mechanized simulation theorem over every possible execution or distributed merge.

## 3. Formal and finite-state evidence

The Lean files are checked with the pinned Lean 4.19.0 toolchain. The finite Python models and the independently expressed TLA+ recovery model supplement induction with executable bounded checks. Controlled negative models are used to assess the sensitivity of the invariants. These are model-level falsification experiments, not observed failures of a deployed system.

| Model | Reference coverage | Outcome |
|---|---|---|
| Aggregate settlement | 52 distinct states; 94 edges | Bounded pass; 3 negative controls detected |
| Symbolic authority | 2 states; 51 policy queries | Bounded pass; 7 negative controls detected |
| Payment and redemption | 144 states; 1,080 edges; 144 snapshot roundtrips | Bounded pass; 7 negative controls detected |
| TLA+ recovery | 48 distinct states; 101 generated states; 0 queued | Bounded pass; 5 negative controls detected |
| Python differential representations | 990 cases; 2,970 observation points | All matched |

The state counts are counts of distinct states and edges in their respective models, not counts of arbitrary histories or production executions. The TLA+ model checks eight invariants, including accounting consistency, binding, nonnegativity and separation of durable facts from volatile replies. TLC 1.7.4 completes the reference enumeration; the five controlled deviations produce invariant counterexamples. Liveness and fairness are outside this safety experiment.

The two Python stores use materialized balances/payment records and event-derived balances respectively. The grid varies starting money, stock, price, attempts and rehydration. Both are authored within this research project; they provide independently expressed representations, not independent invention by unrelated implementers.

Sources: [settlement](../evidence/bounded-v0.1.json), [authority](../evidence/authority-v0.2.json), [payment](../evidence/concurrent-v0.3.json), [TLC summary and logs](../evidence/tlc-v0.4/), [differential evidence](../evidence/independent-v0.7.json). The latter's ordered observation digest is `433509c5c53d24fb6f2e5eabfead570b4503b07ce2405f475c7e1fdddc775f68`.

## 4. Runtime research

### 4.1 Experimental scope

All runtime experiments use the exact upstream revision identified above. Source manifests verify selected upstream files by SHA-256, and the CI build uses the pinned Rust toolchain and isolated in-memory runtime. There are no production deployments or modifications to the upstream chain. The experimental issuer uses synthetic assets; its private state tracks supply, purses and live payments, with bounded Nat arithmetic and serialized state transitions.

The synthetic bootstrap experiment tests initialization and a public interface that does not expose minting. Its host-local gate is a test policy, not actual Casper admission. No exclusive production reserve authority or complete capability confinement theorem follows from this experiment.

### 4.2 Witnesses and acceptance

| Test group | Passing tests | What is established within the fixture |
|---|---:|---|
| Genesis/runtime characterization | 4 | Typed-name and initialization observations; replay witness |
| Existing native settlement | 5 | Ordinary settlement, refusal, keyed observations and explicit rollback properties |
| Rholang Nat issuer | 3 | Competing payment consumption, refusal preservation and bounded supply |
| Lexical bootstrap | 3 | Fixture initialization policy, replay and public interface observations |
| Issuer runtime refinement | 5 | Checkpoint-level replay, explicit rollback and recovery observations |
| Common issuer comparison | 1 | Shared business trace and consumed-offer behavior |
| **Total** | **21** | **No failed, ignored or filtered tests in the recorded run** |

The v0.10 refinement suite compares 16 paired play/replay checkpoint roots across four histories, requiring trace exhaustion and independent outcome assertions. The explicit rollback test restores both the fixture state and the expected root. The discarded-reply experiment consumes and ignores a response value, then observes the resulting state. It is not a physical transport failure or a durable operation-ID recovery protocol.

The competing requests are within isolated terms and do not establish multi-validator conflict resolution. Checkpoint/reset is not a process crash or durable disk recovery. No claim is made about arbitrary scheduler histories, complete replay cost equivalence, network admission or production fault tolerance.

Sources: [runtime integration](../spec/runtime-integration.md), [native settlement](../spec/runtime-refinement.md), [Nat prototype](../spec/rholang-prototype.md), [bootstrap](../spec/lexical-bootstrap.md), [issuer refinement](../spec/issuer-runtime-refinement.md), [v0.12 CI](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678).

### 4.3 Shared exchange workload

The experiment follows the business-level purchase/refund scenario reported in [Oros value-games #5](https://github.com/Oros-AI/value-games/issues/5#issuecomment-7078245708). Each issuer represents money and widget brands. The native-backed path uses the pinned upstream Nat ERTP implementation with a fixture-only publication substitution. The contract-level path uses the smaller experimental Rholang issuer. Adapters translate the narrow common interface while the application terms and acceptance observations remain identical.

Alice begins with 10 units of money and a shop begins with one widget. The price is three units. A successful purchase changes ownership; a second attempt is refunded because stock is exhausted. Both issuer campaigns reproduce:

| Observation | Wallet | Closet | Shop proceeds | Shop stock |
|---|---:|---:|---:|---:|
| Initial | 10 | 0 | 0 | 1 |
| Bought | 7 | 1 | 3 | 0 |
| Sold out/refunded | 7 | 1 | 3 | 0 |
| Checkpoint/reset | 7 | 1 | 3 | 0 |

Both consumed offer identities refuse a subsequent deposit and report not-live after checkpoint/reset. State-root equality is required for replay within the same representation, not between the different representations. Behavioral agreement means equality of selected application observations, not internal encoding or full API equivalence.

This is an executable two-implementation witness on one runtime. Oros/IC/Loam/OCapN is an external reference scenario, not a third implementation executed by this study. Cross-runtime transport, independent teams, arbitrary offer safety and full interface equivalence remain open.

## 5. Quantitative evaluation

### 5.1 Experimental protocol

The measured source commit is [f00f7a1](https://github.com/aixaria0/rev-settlement-spec/tree/f00f7a1e692bb691e3f7ef5bebc2032d22f0b3ce). The [successful CI run 48217515678](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678), job 148009053805, uses one Ubuntu 24.04 CI runner, a debug test build and fresh isolated in-memory campaigns. One warm-up pair is excluded. Seven measured pairs alternate backend order. The observed business trace matches in every pair.

Charged Phlo is reported by runtime evaluation accounting. Common-workload costs include setup, purchase, refund, observation, retry and cleanup; factory/adapter installation is reported separately. Wall times measure evaluation and checkpoint/reset phases, excluding instrumentation output, external scans and full network/application latency. Retained serialized key/value bytes sum the history, roots and cold stores; they include contract bodies and retained history, not only live current-root state. Native actions are coalesced checkpoint observations.

The unit of replication is one complete paired campaign, not each operation in the campaign. The study reports medians and ranges, not claims of statistical significance. The native issuer implements more functionality than the small Nat prototype; identical application terms do not imply feature-equivalent implementations.

### 5.2 Results

All values are medians of seven samples. Reduction = 100 × (1 - prototype/native).

| Metric | Native ERTP | Rholang Nat | Reduction |
|---|---:|---:|---:|
| Installation Phlo | 224,011 | 40,282 | 82.02% |
| Common-workload Phlo | 212,283 | 133,398 | 37.16% |
| Purchase Phlo | 36,846 | 23,957 | 34.98% |
| Refund Phlo | 23,571 | 16,630 | 29.45% |
| Common evaluation (ms) | 668.189 | 472.120 | 29.34% |
| Installation evaluation (ms) | 527.027 | 93.248 | 82.31% |
| All evaluation (ms) | 1,195.216 | 565.430 | 52.69% |
| Checkpoint/reset (ms) | 252.609 | 152.824 | 39.50% |
| Evaluation + checkpoint/reset (ms) | 1,446.824 | 718.405 | 50.35% |
| Trace events | 901 | 482 | 46.50% |
| Final retained serialized bytes | 134,807 | 28,964 | 78.51% |
| Retained byte growth after setup | 19,868 | 7,458 | 62.46% |
| Final retained records | 138 | 51 | 63.04% |

All-evaluation wall-time ranges: native 1,190.162–1,649.114 ms; prototype 561.833–822.214 ms. Medians of different phases need not sum to the median of the total. Phlo and the recorded structural counts repeat exactly across the seven measured campaigns of each backend. These are descriptive results for the chosen fixture, not a general benchmark of Rust versus Rholang.

The native fixture records 16 coalesced ERTP Put actions and 790 bytes of corresponding Put values; the contract-only fixture records zero in that particular native domain. Both record zero Delete actions there. This does not mean that the contract has no storage cost or that the native domain has been removed from the upstream implementation.

A separate local Python experiment measures median 990-case grid times of 486.262 ms for the materialized store and 1,803.630 ms for the event-derived store. It illustrates the effect of the chosen reference implementations, not Rholo runtime cost. It is not pooled with the CI measurement.

Raw results: [runtime summary](../evidence/tcb-v0.12/summary.json), [derived metrics](../evidence/tcb-v0.12/derived.json), [measurement provenance and integrity manifest](../evidence/tcb-v0.12/README.md), [Python timings](../evidence/synthetic-performance-v0.12.md).

## 6. Trusted computing base and architecture decision

The pinned source inventory counts 23 named operations in the complete native ERTP dispatcher: 13 state-related operations/queries and ten Set/CopyBag algebra operations. The conservative REV-only design has an eight-operation named boundary. The reserve-only design hypothesis has two settlement transitions. Under that design assumption, the arithmetic reduction in REV-specific operation names is (8 - 2)/8 = 75%.

Operation-name count is a proxy for the breadth of an interface, not code volume, audited complexity, exploitability, actual security risk or total TCB. No upstream native code is removed in this work. General evaluation, deterministic names, charging, persistence, replay, validation and finality remain trusted. Contract accounting remains in the semantic trust boundary of applications relying on that issuer.

| Responsibility | Candidate location | Evidence status |
|---|---|---|
| Reserve conservation and settlement | Native | Proposed boundary; actual integration open |
| Purse/payment lifecycle | Rholang | Nat fixture evidence |
| Supply/backing accounting | Contract plus native settlement | Abstract models; actual REV refinement open |
| Authority delivery and attenuation | Trusted installation and runtime/contract policy | Symbolic and synthetic evidence |
| Deterministic execution and storage | Runtime | Selected checkpoint/replay witnesses |
| Distributed consensus, merge and finality | Consensus/runtime | Full qualification open |

The contract approach is a candidate for reducing permanent asset-specific native policy, not a proven reduction in the application's complete trust requirements. The experimental data justify further evaluation. They do not warrant removal of existing production functionality.

## 7. Threats to validity and open obligations

**Construct validity.** The prototype covers a narrow Nat API, whereas the native implementation provides additional algebra and interface behavior. The measured difference includes this implementation-scope difference. A feature-equivalent experiment would be needed to isolate architectural effects.

**Internal validity.** One CI runner, a debug build, fixed workload, in-memory state and seven paired samples constrain the timing interpretation. Alternating order mitigates but does not eliminate scheduling or resource noise. No dedicated CPU, RSS, physical database-size or throughput measurement is available.

**External validity.** The common test does not measure load scaling, contention latency distributions, validator count, fork/merge behavior or real transaction fees. Competing requests in the correctness suite are not a contention benchmark. The experiments cannot establish performance on production hardware or larger workloads.

**Formal validity.** The models assume well-defined transition effects, authoritative outcomes and a specified possession policy. The real production refinement relation, full authority confinement and accounting across all native reserve writers remain open. Retained-state equality and selected outcome checks are insufficient to establish these properties universally.

**Reproducibility.** Source hashes, toolchain pins, raw logs and deterministic summaries support reproduction within the experiment. Independent replication by another researcher has not occurred. The external Oros implementation was not executed here.

**Engineering history.** The evidence retains failed harness runs, including missing build prerequisites, unsupported aggregate enumeration over historical state, a reset-related fixture issue and stack exhaustion in the initial native comparison. Corrections follow documented runtime conventions; no failed execution is counted as a successful witness. The final evidence reflects the corrected harness.

## 8. Conclusion

The central contribution is a layered argument: formal accounting obligations and bounded falsification, a working contract-level Nat issuer, direct application-level comparison against an existing native-backed issuer, and quantified cost observations on the same pinned runtime. The results support the feasibility of moving the tested asset-accounting behavior into Rholang. They also show that reducing asset-specific native policy is an architectural question distinct from amount-algebra correctness and total TCB size.

The proposed reserve-only REV boundary remains a design hypothesis. Before an adoption decision, the research requires actual reserve/issuer integration, production genesis qualification, compatibility across asset algebras, complete refinement through consensus and merge, physical recovery tests, feature-equivalent scaling and independent review. The appropriate next decision is whether to pursue that qualification, not whether to deploy the experimental issuer.

## 9. Evidence index and reproducibility

All paths are relative to the repository. The immutable evidence baseline is 993f05fc75252b3cf564ad99cf95c1128b1bc589. Use existing isolated test workflows, not a live network.

| Stage | Primary artifact |
|---|---|
| 01 — Accounting | [Specification](../spec/settlement.md), [Lean](../formal/Settlement.lean), [finite evidence](../evidence/bounded-v0.1.json) |
| 02 — Authority | [Specification](../spec/authority.md), [Lean](../formal/Authority.lean), [finite evidence](../evidence/authority-v0.2.json) |
| 03 — Payment lifecycle | [Specification](../spec/concurrent.md), [Lean](../formal/Payment.lean), [finite evidence](../evidence/concurrent-v0.3.json) |
| 04 — Recovery | [TLA+ specification](../spec/recovery-tla.md), [TLC evidence](../evidence/tlc-v0.4/) |
| 05 — Genesis characterization | [Specification](../spec/runtime-integration.md), [runtime evidence](../evidence/runtime-v0.5/) |
| 06 — Native settlement | [Specification](../spec/runtime-refinement.md), [runtime evidence](../evidence/runtime-v0.6/) |
| 07 — Synthetic comparison | [Specification](../spec/independent-invention.md), [evidence](../evidence/independent-v0.7.json) |
| 08 — Nat prototype | [Specification](../spec/rholang-prototype.md), [runtime evidence](../evidence/runtime-v0.8/) |
| 09 — Lexical initialization | [Specification](../spec/lexical-bootstrap.md), [runtime evidence](../evidence/runtime-v0.9/) |
| 10 — Runtime refinement | [Specification](../spec/issuer-runtime-refinement.md), [runtime evidence](../evidence/runtime-v0.10/) |
| 11 — Executable comparison | [Specification](../spec/actual-issuer-comparison.md), [runtime evidence](../evidence/runtime-v0.11/) |
| 12 — Quantitative TCB | [Review](../spec/tcb-review-v0.12.md), [raw evidence](../evidence/tcb-v0.12/) |
| 13 — Research synthesis | This manuscript |

Verification anchors: [model CI 48217515708](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515708) (model, Lean, TLC all passed); [runtime CI 48217515678](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678) (21 tests passed); [measurement artifact](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678/artifacts/16243643847). The artifact's recorded ZIP SHA-256 is `db7df3ec10a2beb24bd315cb17cec673c51f9dcf83db646658c9e547c2168f4b`. Consult the evidence README files for the precise reproduction procedure and known limitations.

## Acknowledgments and review status

The research is motivated by Dan Connolly's discussion of amount algebra and reserve architecture in Rholo #758, including his proposed separation of native settlement from contract-level issuer policy. The discussion and the Oros reference scenario are credited as prior context, not as evidence of endorsement or coauthorship. His [preliminary response](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7536304379) explicitly did not constitute careful review. This manuscript remains a draft for independent technical assessment.

## References

1. Rholo, [issue #758 and architectural discussion](https://github.com/rhovision-org/rholo/issues/758).
2. D. Connolly, [REV reserve decision sketch](https://gist.github.com/dckc/8ade78de0791a99f36acd17ce4408c34/1fc3b86684a0d83bf71e1a1d62e9a32f5b500629).
3. Agoric, [Amount.tla](https://github.com/Agoric/agoric-sdk/blob/bf1af1f7a8be4d5fb5c94c2a5f60cf9941af6516/packages/ERTP/spec/Amount.tla).
4. Oros, [value-games #5 reference experiment](https://github.com/Oros-AI/value-games/issues/5#issuecomment-7078245708).
5. Rholo, [pinned source revision](https://github.com/rhovision-org/rholo/tree/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e).
6. Lean, [Lean 4.19.0](https://github.com/leanprover/lean4/releases/tag/v4.19.0).
7. TLA+ tools, [TLC 1.7.4](https://github.com/tlaplus/tlaplus/releases/tag/v1.7.4).
8. A. Fani, [REV settlement research evidence baseline](https://github.com/aixaria0/rev-settlement-spec/tree/993f05fc75252b3cf564ad99cf95c1128b1bc589), December 2026.
