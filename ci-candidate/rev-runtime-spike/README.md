# REV runtime spike — synthetic persistence witness

Stage 5 research, based on 46a90052bc2dd05588422a72b3a7cd1da69943c7.
This executable is a closed synthetic accounting experiment in Python and
SQLite, not a Rholo implementation, production settlement service, or a
four-method native ABI. No real asset, external service or authorization
mechanism is accessed. The native-side and issuer-side effects are distinct
logical transitions in one transactional store. This is deliberately not
an assumption that Rholo provides the same cross-layer commit boundary.

The spike reuses the stage 3 snapshot projection and stores an immutable
request/result history alongside the current synthetic snapshot. Each
accepted transition is validated against R >= S + F + P and E + R = 100.
The closed fixture starts with zero margin, which is also checked on each
transition. Durable journal entries include definitive refusals; observations
and repeated requests do not independently create accounting effects.

Run:
```sh
python ci-candidate/rev-runtime-spike/test_spike.py
```

Nine tests cover funding/credit/redemption, outstanding liabilities,
zero-valued payment lifecycle, refusal, reopening a completed database
and retrying the same request, mismatched request identity, explicit
precommit rollback, competing deposits from two SQLite connections, and
replay in a second independent database using the same implementation.

The explicit rollback test is NOT a process-kill or power-loss test.
SQLite serializes the competing deposits; this is NOT a DAG merge witness.
Replay is over an identical ordered journal, not a proof that independent
inventions interoperate. SHA-256 digests refer to synthetic JSON snapshots,
not Rholo roots. No Phlo measurement or performance comparison is claimed.
The implementation trusts fixture commands and omits real authorization,
native vault state, actual capability identities, production error schemas,
multi-validator consensus and the precise native ABI. It is not suitable
for deployment. A single SQLite transaction is stronger than the unproved
Rholo cross-layer commit premise.

Stage 5 remains partially complete: executable synthetic evidence exists,
but the actual Rholo candidate, representation decision, authority grant,
ABI, and runtime refinement remain open. No upstream law, corpus, PR #759,
or deployed state changed. The next actual runtime implementation must
use a recorded architecture decision and an isolated pinned Rholo checkout,
and compare the approved candidate to the eight-method baseline with real
runtime, Phlo, replay and merge evidence.
