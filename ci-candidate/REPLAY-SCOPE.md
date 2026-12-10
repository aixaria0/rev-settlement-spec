# Replay qualification scope

The new test uses two independently initialized in-memory RuntimeManagers,
each executing three ordered blocks from the same genesis. For each block,
the normal play and replay paths must agree on the committed root, and keyed
observations after reset must match expected balances and payment liveness.
The root histories must agree across the two fixtures.

This is a deterministic execution and in-process checkpoint/reset witness,
not a network-level recovery or a proof of concurrent DAG merge refinement.
Existing Rholo recovery and merge tests are run separately as upstream
regression gates; their success does not establish ERTP-specific convergence.

The fixture uses a seeded deployer and zero phlo price, as in the upstream REV block fixture. It checks both reducer success and the processed deploy verdict (including system pre-charge errors), plus a non-stuttering root for each fixture block. Fees are not being benchmarked by this test.
