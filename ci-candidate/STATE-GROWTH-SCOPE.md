# Bounded state-growth characterization

Four isolated in-memory campaigns: pinned native baseline and optimized Nat
issuer, each with live-only issuance and mint-plus-deposit consumption.
One purse, unit-value payments, a fresh runtime per campaign. Each operation
must return the fixture continuation. At 10, 100 and 1,000 payments, checkpoint
and reset, then assert purse balance and liveness of the most recent payment.
Zero is a post-setup storage reference point. This does not enumerate all
holdings or establish an unbounded supply theorem.

The latest handle is retained in the fixture, not a client wallet containing
all payments. The state being characterized includes issuer ledger records
and accumulated RSpace history. Retained serialized keys and values in the
three named stores are not physical disk, RSS, a live-root footprint, or the
isolated size of a tombstone. Live-only and consumed workloads have different
operation counts and must not be subtracted to claim exact tombstone cost.
The recent ten-operation median is a local trend, not a scaling-law proof.
Timing is debug-profile, single-runner, single-campaign-per-mode evidence.

The native and optimized contracts use the common upstream dispatch as in
the paired benchmark, after the actual narrowed candidate passes regression
gates. No production network, state, or configuration is touched. The cap
is deliberately 1,000, not 10,000; report resource/test failures as failures,
not omitted samples. Do not extrapolate beyond the measured range.
