# Experimental Nat issuer — v0.8
Research-only synthetic Rholang contract; no REV or native ERTP operations.
A single private state channel contains total supply, purse map and live
payment map. Every balance-changing operation consumes that state and
produces its replacement. Purse/payment handles are fresh Rholang names.
Deposit checks both maps before consuming the live payment entry.
Issuer and mint are separate send-only facets; the mint is intentionally
exported by a test fixture on a public test channel, not a qualified bootstrap.
Mint checks against i64::MAX before addition. Zero mint is permitted;
withdrawal requires a positive amount. No burn, amount math, or REV settlement.
Handles are bearer values, not actor identities. An absent map entry does not
distinguish spent from foreign/unknown. This is not the full ERTP API.

The actual runtime fixture attempts competing deposits, refusal preserving
a live right, checkpoint/reset then retry, and competing bounded mints.
Test assertions require replies and balances, not simply successful evaluation.
The two competing requests are in one Rholang term; no distributed merge
or parallel scheduler guarantee is claimed. The single shared state channel
is a deliberate conservative prototype choice with contention and map-size
costs to measure. State replacement and replies may be separate effects;
the real rollback/refinement relation remains open. No production authority,
security, deployment or compatibility conclusion follows from these tests.

Pinned upstream runtime revision: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.
Execution status is recorded in CI. No upstream changes.
