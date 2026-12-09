# Genesis runtime integration — v0.5 source spike

Source pin: rhovision-org/rholo c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.
No upstream changes, production operations or acceptance verdict.

## Observed call paths

- [Genesis play](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/src/runtime_manager.rs#L1352-L1399) resets the pre-state and invokes the common process_deploy path. The latter builds a NormalizerEnv and has a speculative-to-sequential fallback ([L940–996](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/src/runtime_manager.rs#L940-L996)).
- [Genesis replay loop](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/src/runtime_replay.rs#L242-L261) passes a cost-accounting flag. The no-cost path calls replay_deploy_eval ([L368–384](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/src/runtime_replay.rs#L368-L384)), which independently constructs NormalizerEnv ([L477–505](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/src/runtime_replay.rs#L477-L505)).
- [NormalizerEnv](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/models/src/normalizer_env.rs#L44-L66) constructs the deploy and deployer IDs plus attachments as ByteArrays, not private names.
- [Play evaluate_with_env](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/runtime.rs#L331-L361) and [replay evaluate_with_env](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/runtime.rs#L689-L719) pass the explicit map into source normalization.
- [resolve_new / add_urn](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/reduce.rs#L2382-L2446) resolves a global URN before a local injection. Unknown binding fails; a collision with a global URN would shadow the grant.

## Critical finding: environment capture

[normalize_new](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/normalizer.rs#L657-L710)
copies the entire input environment into New.injections, not just bindings
referenced by that New. Injecting a private name into the evaluation map may
therefore propagate that name into unrelated nested terms. This is a source-level
observation, not evidence that a public caller can extract the name.
Persistence, sort, quote/unquote, substitution, matching, export and serialization
must be checked before any such injection can be considered confined.
The runtime probe characterizes an unused binding explicitly.

## Candidate implementation boundary

Do not add a global URN, trust the public signing identity, rely on an ordinal
alone, or infer installation authorization from a disabled cost-accounting flag.
Define a host-only explicit installation context, validated against the exact
blessed artifact and trusted genesis assembly. Derive the same domain-separated
typed capability from canonical consensus inputs in play and replay. Reject
duplicate/missing/ambiguous blessed artifacts and any global URN collision.
Propagate the same context through speculative fallback and replay. Failed
installation must fail genesis rather than quietly proceed; an environment
binding alone does not prove successful installation.

Before adopting this approach, restrict environment injection capture to what
the lexical scope actually needs and demonstrate that no residual public
process can carry the capability. Filtering to directly referenced URIs alone
may not be sufficient for lexical closures; prove the behavior of nested and
quoted terms. An alternative is a trusted host-installed private channel or
closure that avoids broad per-deploy injection entirely. Compare both with
retaining the conservative native design.

## Runtime probe

The disposable test fixture uses the actual upstream runtime and a synthetic
private name unrelated to REV. Four checks: typed name versus byte array,
unused injection capture, host-injected play/replay checkpoint equality,
and refusal of the synthetic URI with no injected environment.
Run the pinned workflow or use runtime/run_probe.sh on a clean isolated
checkout. The script checks hashes of reviewed source files before testing.
A successful probe would establish only these four narrow facts, not the
actual genesis bootstrap or noninterference of the eventual contract.

Local Android Rust toolchain initialization failed before compilation.
The isolated CI job is the execution path; see the run status for results.
No full genesis integration or runtime authority proof is claimed.

## Open acceptance gates

Full trusted bootstrap in both genesis paths; no capture/export or public
reacquisition; no forgery via real admission, serialized terms or other names;
issuer confused-deputy tests; exact redemption-only handler; independent
validator post-state roots, restart and replay; cost and rollback parity;
native/tuplespace settlement and distributed merge refinement.

Disposition: feasible mechanism identified, confinement blocker found,
integration not qualified.
