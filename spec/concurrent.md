# Payment uniqueness and concurrent settlement — v0.3

## Scope

Extend the aggregate reserve model with two purses, two destination vaults,
one fixed payment identity and two fixed redemption identities. The initial
reserve and spendable claims both equal three; this submodel starts already
funded. It complements, rather than replaces, the funding model in v0.1.

The model enumerates all sequential interleavings of complete abstract effects.
It does not yet establish that arbitrary Rholo COMM histories, concurrent branch
merges or native writes refine these effects. No network scheduling, actual
signatures, native storage or liveness property is modeled.

## Linear payment lifecycle

A fresh identity can be issued once by debiting its source purse.
A live payment can be deposited into either purse. Successful deposit
atomically consumes the right and credits its destination. A refusal preserves
the live right; the losing concurrent deposit and any later retry have no
committed effect. A spent identity remains spent, including after observation
or recovery. Reissuance requires a different identity, outside this small model.

Lean proves over arbitrary-length abstract histories for one fixed identity:
- At most one successful credit.
- A spent state is absorbing.

The executable state graph additionally checks competing destination orders,
per-purse accounting, conservation and a backing-preserving resurrection mutant.

## Bound redemption lifecycle

Each fixed ID denotes one immutable intent (source purse, destination vault,
amount). In a real implementation this must include the issuer, authenticated
principal/authorization context, purpose and appropriate network scope.
The two fixed IDs in this model are not a proof of collision resistance or
request-authentication. Conflicting reuse is a stuttering action by construction,
not evidence that a runtime API rejects mismatched payloads.

    unused -> pending -> paid -> confirmed
                      -> refused -> restored

Reserve decreases spendable holdings and creates a pending liability.
A native paid outcome reduces the reserve, pays the bound destination, and
extinguishes the economic pending liability even if no reply is received.
A definitive refusal preserves the liability until it is restored to the
original purse. An unknown response never authorizes compensation.
Only a durable definitive refusal permits restoration, and only once.
The abstract paid and refused outcomes are mutually exclusive. Their durability
and linearization are explicit assumptions to discharge in runtime refinement.

For this initially funded model F=0. P is the sum of pending and definitively
refused-but-not-restored claims. S is purse balances plus live payment amounts.
The checker verifies R = S + P and R + external wallet balances = initial total,
as well as per-purse, per-destination and per-operation consistency.

Lean proves for arbitrary-length abstract histories of a single redemption ID
that payout count plus refund count is at most one and that paid states cannot
transition to restoration. The counts track abstract effects, not observed
messages. The proof does not establish distributed serializability.

## Recovery boundary

Every reference state is JSON-serialized and decoded into the same immutable
state; missing replies and retries leave committed state unchanged.
This is an ideal complete-snapshot representation test, not a crash-consistency
or real checkpoint proof. It does not simulate torn writes, stale snapshots,
replica divergence, concurrent conflicting branches or physical storage.
A real implementation must prove the authoritative outcome remains available
after interruption and replay, and that recovery cannot repeat an effect.

## Negative controls

The checker introduces double deposit, resurrection of a spent payment while
keeping backing intact, duplicate payout, wrong destination, wrong source,
compensation from an unknown outcome and compensation after successful payout.
All produce counterexamples in the mutated abstract graph. These are not
observations of the Rholo runtime.

## Remaining obligations

- Bind caller-supplied operation identities to exact payloads and capabilities
  in a real API; explicitly test identical retries, mismatches and ID reuse.
- Prove multi-identity and arbitrary-value refinement, including funding,
  payment creation and refusal, bounded arithmetic, self-transfers and fees.
- Establish actual COMM/native atomicity, concurrent conflict resolution,
  distributed branch merge and checkpoint/replay properties.
- Qualify deterministic genesis capability delivery and public issuer policy.
- Compare native and Rholang issuer designs using the same independent workload.

No implementation or adoption decision is claimed.
