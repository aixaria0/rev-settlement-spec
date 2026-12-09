# Quantitative TCB review — v0.12

## Scope and decision boundary

This stage quantifies the architectural inventory and the measured cost of
the existing two Nat issuer implementations. It does not qualify the
proposed reserve-only REV implementation, which has not been integrated
into Casper genesis or native reserve settlement. No code is removed from
upstream. Reducing native operation names is not equivalent to reducing
the entire trusted computing base.

## Pinned source inventory

- Upstream: [Rholo c9465acd](https://github.com/rhovision-org/rholo/tree/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e).
- [Native ERTP dispatcher](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/system_processes.rs#L3009-L3564).
- [Native prefix and storage types](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rspace/src/native_store.rs#L38-L54).
- [Reserve decision sketch](https://gist.github.com/dckc/8ade78de0791a99f36acd17ce4408c34/1fc3b86684a0d83bf71e1a1d62e9a32f5b500629), content SHA-256 6a980a6e8904f2eef0032a49d5e4603b01b7321c134f278a21783afe9fa21706.
- [Static inventory](../evidence/tcb-v0.12/static.json): 23 named dispatch arms, comprising 13 state-related operations/queries and 10 Set/CopyBag algebra operations. These are the full current dispatcher, not the REV-only denominator.

The conservative REV-only option retains revBrand, revFund, revRedeem,
revWithdraw, makePurse, balance, deposit and isLive. The reserve-only
proposal retains revFund and revRedeem. The named-operation reduction
is (8-2)/8 = 75%, conditional on implementing that proposal.
PREFIX_ERTP (0x0A) and its two leaf kinds (brand registration and holding)
would no longer be needed if the proposal and non-REV issuer migration
were complete. Existing general state, contract code and consensus
semantics remain required. There is no measured percentage reduction in
whole TCB size, code lines, vulnerability count or consensus risk.

| Responsibility | Intended enforcement in reserve-only design |
|---|---|
| Vault conservation and reserve outflow bound | Native |
| Redemption capability confinement | Native + trusted installation + Rholang |
| Purse/payment lifecycle and issuer backing | Rholang |
| Deterministic normalization, reduction, metering, storage and replay | Runtime |
| Merge, validation and finality | Consensus/runtime |
| Application trust in a particular issuer | Application/issuer policy |

## Method and measured evidence

[Successful runtime run 48217515678](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678),
job 148009053805, measured commit f00f7a1e692bb691e3f7ef5bebc2032d22f0b3ce.
All 21 runtime tests passed. One warm-up pair is excluded from the summary;
seven fresh measured pairs use alternating backend order on the same
Ubuntu 24.04 CI runner and debug test build. The existing common Rholang
workload and all business observations remain unchanged. The native kit
uses the full pinned ERTP contract with fixture-only publication substitution;
the prototype is a deliberately smaller, Nat-only implementation. Both use
the upstream in-memory runtime assembly with the manager retained for
measurement. All seven pairs produced identical initial, purchase, refund
and recovered balances and rejected reuse of the consumed offers.

Phlo is read directly from EvaluateResult.cost.value. Installation includes
factory and adapter terms (steps below 4); the common workload includes setup,
purchase, refund, observation, retry and cleanup terms (steps 4 onward).
The isolated purchase and refund terms are steps 20 and 40. These are
runtime evaluation costs, not a live deploy fee, block cost or gas price.

Wall-time measurements use Instant around evaluate and separately around
checkpoint and reset. They do not include instrumentation output, external
storage scans, initial runtime assembly or full application/network latency.
The five checkpoints per campaign record trace event counts and coalesced
native PREFIX_ERTP Put/Delete actions, not every individual native write.
The ERTP value bytes are the sum of Put value lengths (not key or trie overhead).

Storage measurements sum the actual key/value byte lengths retained across
rspace-history, rspace-roots and rspace-cold after each checkpoint/reset.
They include retained historical roots, nodes and serialized contract bodies;
they are not current-root live size, physical database size or peak memory.
The post-setup growth metric subtracts the initial checkpoint from the final
checkpoint in each sample to separate the large initial code footprint.

## Results

All values below are medians of seven measurements. The reduction is
1 - prototype/native. Phlo, trace counts, native actions and retained byte
counts were identical across all seven repetitions for each implementation.

| Metric | Native ERTP | Rholang prototype | Reduction |
|---|---:|---:|---:|
| Installation Phlo | 224,011 | 40,282 | 82.02% |
| Common-workload Phlo | 212,283 | 133,398 | 37.16% |
| Purchase Phlo | 36,846 | 23,957 | 34.98% |
| Refund Phlo | 23,571 | 16,630 | 29.45% |
| Common evaluation wall time (ms) | 668.189 | 472.120 | 29.34% |
| Installation evaluation wall time (ms) | 527.027 | 93.248 | 82.31% |
| All evaluation wall time (ms) | 1,195.216 | 565.430 | 52.69% |
| Checkpoint + reset wall time (ms) | 252.609 | 152.824 | 39.50% |
| Evaluation + checkpoint/reset wall time (ms) | 1,446.824 | 718.405 | 50.35% |
| Trace events | 901 | 482 | 46.50% |
| Coalesced PREFIX_ERTP Put actions | 16 | 0 | 100% |
| Coalesced PREFIX_ERTP Delete actions | 0 | 0 | Not applicable |
| PREFIX_ERTP Put value bytes | 790 | 0 | 100% |
| Initial retained serialized bytes | 114,939 | 21,506 | 81.29% |
| Final retained serialized bytes | 134,807 | 28,964 | 78.51% |
| Retained byte growth after setup | 19,868 | 7,458 | 62.46% |
| Final retained records | 138 | 51 | 63.04% |

Timing medians of separate phases need not add to the median of their sum.
All-evaluation wall-time ranges: native 1,190.162–1,649.114 ms,
prototype 561.833–822.214 ms. Individual samples and all ranges are
available in the raw [summary](../evidence/tcb-v0.12/summary.json)
and [derived metrics](../evidence/tcb-v0.12/derived.json).
The previously measured Python reference-store timings are separate
[supplementary evidence](../evidence/synthetic-performance-v0.12.md), not
runtime measurements.

## Interpretation and remaining gates

The measured prototype performs the chosen Nat workload with fewer charged
Phlo units, trace events and retained serialized bytes, and without
writing PREFIX_ERTP. This provides evidence that the current native ledger
is not necessary for this particular application trace. It does not establish
that every workload, asset algebra or reserve-only production design will
be cheaper. The native contract implements substantially more functionality;
the observed difference is not a controlled estimate of language efficiency.
A single CI runner, seven repetitions, in-memory store and debug build do not
establish general latency, throughput, physical storage, CPU or peak RSS.
The zero native writes are observations of this synthetic prototype, not proof
of complete removal of a native prefix from Rholo.

Full qualification still requires actual REV reserve-only handlers and
Casper genesis authority delivery, all original REV compatibility tests,
concurrent and distributed merge refinement, all asset algebras, physical
crash consistency, equivalent-feature scaling experiments, and independent
review. Oros/OCapN was not executed. No mainnet adoption decision, external
network interoperability or full TCB reduction is claimed.

Disposition: stage-12 static inventory and scoped runtime measurements
complete; reserve-only architecture qualification remains open.
