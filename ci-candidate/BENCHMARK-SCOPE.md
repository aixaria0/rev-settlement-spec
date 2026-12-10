# Paired Nat ERTP benchmark

One warm-up pair and seven measured pairs in alternating order, on the same
CI runner and debug-profile binary. Each variant gets a fresh in-memory
runtime and identical public object workload: install, kit/purse setup,
mint 7, deposit 7, withdraw 3, then observe balance 4 and payment liveness.
The baseline is the exact pinned upstream ERTP contract; the candidate is
the narrowed Rholang contract. Both use the exact upstream Rust dispatch
in the same binary, since the baseline needs native makeKit. This isolates
the Nat issuer implementation; it does not measure the dispatch guard.
The full narrowed dispatch is tested separately earlier in CI.
Only fixture publication is
substituted in both contracts. Every observation is asserted.

Phlo is reducer-reported evaluation cost, not a monetary fee. Timings are
wall-clock evaluation, checkpoint and reset separately; no claim about
mainnet throughput or release-build latency. Retained serialized key/value
bytes in the three named in-memory RSpace stores include history and are
not live-root footprint, RSS, or disk usage. Raw samples include warm-up;
medians exclude it. A slower candidate is a valid result.
