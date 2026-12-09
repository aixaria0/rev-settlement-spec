# Runtime refinement evidence

- Source pin: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e
- Probe commit: a78a290d445868e2d7c3e393a3c6fe1310c99bca
- [Successful CI run 48206641177](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48206641177), job 147972090802.
- Four genesis probes and five refinement probes passed; none ignored or filtered.
- First failed run 48205374556: aggregate supply read refuses historical enumeration.
- Second failed run 48206121817: superseded by fixture correction at a78a290.
- Raw successful job log retained losslessly in gzip; SHA-256 manifest included.

The refinement fixtures use known host-seeded holdings and in-memory runtime state.
The keyed read is not a global supply enumeration. Explicit revert is not a
distributed crash or deploy-manager failure proof. No external reachability claim.
