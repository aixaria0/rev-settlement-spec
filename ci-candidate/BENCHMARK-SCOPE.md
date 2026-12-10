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

## Optimization experiment

Run the original native, narrowed unoptimized, and narrowed optimized
contracts on the same runner and shared upstream dispatch. Rotate the
three execution positions over eight trials (trial zero warm-up); 24
campaigns and 144 operation samples. The optimized variant binds the
withdraw balance and deposit sum once rather than recomputing them.
It preserves the existing Int check, authority checks, liveness checks,
state restoration on refusal, aggregate supply and tombstone representation.
Additional pattern matching may offset the savings; this experiment is
not an assertion of improvement. The narrowed qualification and replay
gates run against the optimized variant before benchmarking.
