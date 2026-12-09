# Settlement recovery — TLA+ model (v0.4)

This is a separately expressed finite-state model, not generated from the
Python model. It isolates two competing redemption IDs, one purse funded with
2 units, and two distinct native destinations. Amounts are 1 and 2, so both
cannot reserve concurrently without restoring funds. Funding and payment
issuance remain covered in earlier models, not in this submodel.

## Durable facts vs volatile observations

- Issuer phase: unused, pending, confirmed, restored.
- Native outcome: none, paid, refused.
- Volatile reply: none, paid, refused.
- Reserve, purse, wallets, payout/refund counters and native outcomes are
  durable abstract state. Crash drops replies and disables issuer actions;
  native settlement or refusal may still happen while the issuer is offline.
- Restart does not reset durable state. A fresh observation may recover the
  outcome; unknown/missing replies never authorize restoration.
- The native outcome is written with the payout effect in one abstract step.
  The purse debit and reservation are also atomic abstract steps. These are
  assumptions, not demonstrated properties of Rholo's storage or COMM paths.
- Repeated native requests cannot pay again after a durable terminal outcome.

## Safety checks

TypeOK, Nonnegative, Backing, NativeConservation, OutcomeAccounting, Binding,
ReplyAuthentic, OfflineVolatile. Backing counts an unpaid pending obligation
even after definitive refusal until it is restored. Paid but unconfirmed
operations no longer have an economic pending liability. No fairness or
termination claim: the environment may fail or lose replies forever.

## Falsification

The same checker must reject five controlled deviations: accepting a
reservation against stale initial funds, duplicate native payout, wrong
destination, compensation without authoritative refusal and forgetting a
paid outcome on crash. Each must terminate with TLC invariant-violation
exit code 12, an expected named invariant and a state trace. Parse errors,
timeouts and other errors fail the harness. Deadlock checking is disabled
intentionally; the property under test is safety, not progress.

## Reproduction

Pinned upstream TLC v1.7.4 JAR, SHA-256 in tla/tla2tools.sha256 (recorded from
the upstream release download, not an independent signature attestation).
Use Java and:

    python3 tla/check.py --jar /path/to/tla2tools.jar --output /tmp/rev-tlc

The runner invokes TLC with a fixed fingerprint polynomial and one worker,
without a depth or state constraint, and retains full logs and summary.
Fingerprint-based enumeration is bounded model checking, not a proof over
unbounded amounts, IDs or networks.

## Refinement boundary

This is stronger than the v0.3 ideal snapshot roundtrip: a crash is an
explicit transition, native outcomes can race with offline issuer recovery,
and stale requests contend for a shared purse. It does not model torn native
writes, real disk or checkpoint storage, arbitrary concurrent branches,
Byzantine replicas, branch merge, or cryptographic capability admission.
A native outcome cannot be assumed durable merely because this model says
so. Those obligations remain open for runtime refinement. A genuine
distributed branch merge may not serialize these modeled effects; that
requires an explicit conflict/refinement argument and executable witnesses.
