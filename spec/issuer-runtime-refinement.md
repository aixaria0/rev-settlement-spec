# Issuer runtime refinement witnesses — v0.10

## Abstraction and scope

For the v0.8 synthetic Nat issuer, project a quiescent ledger to
(S, P, Q), where S is the stored supply, P is the map of purse balances
and Q is the map of live payment amounts. Require all amounts nonnegative,
S <= i64::MAX and S = sum(P) + sum(Q). Payment identity is a fresh name;
membership of Q is the abstract live predicate. Deletion is the consume
transition of formal/Payment.lean. Mint increases S and one purse;
withdraw moves value from a purse into Q; deposit moves it from Q into
a purse; refusal stutters. This is a proposed abstraction relation,
not a mechanized simulation theorem over the reducer.

At the private-state consumption/replacement boundary, the sequential
model requires exactly one logical successor. Requests and replies are
separate RSpace effects. The test observes completed histories and
explicit checkpoint boundaries rather than claiming that every
intermediate COMM is independently an abstract ledger state.

## Runtime witnesses

Five new tests on pinned Rholo, using the already tested v0.8 contract:
- Four checkpoints for installation/setup/competing deposits/retry.
- Three checkpoints for installation/setup/refusal then valid deposit.
- Three checkpoints for installation/setup/competing bounded mints.
- Explicit soft revert after competition, fixture and output restoration,
  exact restored root, then successful re-execution.
- Six checkpoints for installation/setup/withdraw/discard deposit
  reply/observe/retry. One known live right of 3 between withdrawal and
  deposit, no live right afterward; supply and balances checked.

For each of the four replay histories, require success, trace exhaustion
and equality of each play/replay checkpoint root (16 paired checkpoints
in total). Reset to the preceding root between terms. Observe concrete
postconditions independently of root equality. Supply observations use
only the enumerated fixture; no arbitrary global map inspection claim.

The discarded reply case intentionally consumes but ignores its value.
It tests later state observations and retry, not actual network loss
or durable operation-ID acknowledgement. A checkpoint/reset is not a
physical storage crash or independent node restart. The explicit soft
revert test does not test the Casper deploy manager's automatic failure path.

## Remaining obligations

No actual two-operation reserve binding, no actual Casper genesis
qualification, no proof of arbitrary schedules or malicious clients,
no cross-validator sibling merge or physical crash consistency. The
single-state channel is intentionally conservative and may cause
conflicts. Distributed merge must preserve its linear successor,
and actual REV settlement must discharge the F/P accounting obligations.
Neither the abstract Lean/TLA+ proof nor a passing runtime witness proves
the other without a complete refinement relation.

Pinned upstream: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.
No live operations, new production authority, or upstream changes.
