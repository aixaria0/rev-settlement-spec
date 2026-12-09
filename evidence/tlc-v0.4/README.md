# TLC v0.4 evidence

- Model and harness commit: cd6f023b39fa59d42a9b4477960c049e0fc16446
- GitHub Actions run: https://github.com/aixaria0/rev-settlement-spec/actions/runs/48202250745
- TLC job: 147957256138
- Artifact: https://github.com/aixaria0/rev-settlement-spec/actions/runs/48202250745/artifacts/16237376087
- Artifact digest reported by GitHub: sha256:54f6dc8145c2b30bf5f7f3ccdc0f8febe2c3cd66f386c5a5c676515572d0abf8
- All three CI jobs (model, lean, tlc) completed successfully.
- Full downloaded TLC logs and summary are retained here with file hashes.

Reference: 48 distinct reachable states, 101 generated states, zero queued.
All eight listed invariants held in the bounded reference graph.
Five mutants produced expected invariant violations with state traces.
Generated-state counts include repeated states; they are not distinct histories.
These results apply only to the finite TLA+ model and its stated atomicity
assumptions, not the actual Rholo runtime or distributed merge semantics.
