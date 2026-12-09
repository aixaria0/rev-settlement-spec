# Genesis authority confinement — v0.2 research spike

## Question and pinned source

Can the proposed two-transition REV design preserve exclusive redemption
authority without retaining the existing native issuer ledger?
Source: Rholo `c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e`.
This is a source review and abstract policy model, not an implemented runtime patch.

| Observation | Source | Implication |
|---|---|---|
| ERTP's signing identity is derived from a public string | [standard_deploys.rs L48–56](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/src/genesis/standard_deploys.rs#L48-L56) | Identity alone cannot be the exclusive grant |
| Native name parser requires a name, not matching bytes | [system_processes.rs L275–287](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/system_processes.rs#L275-L287) | Preserve typed possession and exact name equality |
| Native reserve authority is presently confined to Rust | [system_processes.rs L362–390](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/system_processes.rs#L362-L390) | Do not export existing mint or general vault authority |
| Registered native URNs enter the public runtime map | [runtime.rs L167–187](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/rholang/src/runtime.rs#L167-L187) | A fixed public URN is not a private grant |
| Genesis play uses a dedicated installation path and deploy loop | [runtime_manager.rs L1360–1399](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/src/runtime_manager.rs#L1360-L1399) | Candidate trusted injection point; not yet implemented |
| Genesis replay uses its own loop and installation path | [runtime_replay.rs L185–277](https://github.com/rhovision-org/rholo/blob/c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e/casper/src/runtime_replay.rs#L185-L277) | Both paths must construct identical state/effects |

## Candidate and alternatives

Reject checking only the publicly derived deployer identity or publishing a
capability under an ordinary URN. Neither supplies exclusive authority.

Investigate an internal, one-time genesis installation grant delivered only
to the designated blessed ERTP evaluation. A candidate is an additional
private environment binding at the trusted play/replay invocation, never a
global URN. This is a design hypothesis, not an existing API guarantee.
Bind the grant to an exact designated genesis artifact/context rather than a
caller-supplied identity or ordinal alone. Verify normalization behavior,
name allocation, state representation, and replay before selecting it.

Use a distinct typed redemption name and exact native equality, with the
native handler restricted to the reserve payout transition. Do not reuse the
existing mint authority or general reserve-vault authority. Do not assume
secret bytes or randomness supply security on a publicly replicated chain.
Cross-network naming and collision properties require separate analysis.

The public issuer still needs to enforce its own debit and authorization
policy before invoking the private handler. Preventing a direct call is not
enough to exclude a confused deputy. The native bound constrains the payout,
not the solvency of a defective issuer.

## Formal boundary

`formal/Authority.lean` defines a trusted installation transition, public
observation stuttering, possession and a redemption-only acceptance predicate.
Induction proves confinement for all reachable abstract states. Credential
type checks and operation attenuation are separately proved. Holder labels
describe possession, not runtime deployer identity. The theorem assumes
there is no transition that forges or leaks the name; proving this assumption
for real Rholang is the central open obligation.

`model/authority.py` exhaustively checks the tiny symbolic transition graph
and authorization policy. Negative controls deliberately introduce bytes,
identity, URN, wrong-name authorization, public re-grant, facet leakage and
operation broadening. A leaked bearer is intentionally accepted as bearer;
there is no additional invented identity check. These are model witnesses,
not attacks observed on a deployed node.

## Runtime acceptance gates (all open)

- Exact blessed artifact/context and one-shot internal installation; no public
  claim, reinitialization or alias path; fail closed on bootstrap failure.
- Deterministic genesis play/replay, name allocation and post-state roots;
  checkpoint/restart and independent validators reconstruct the same authority.
- Check actual name parser, equality, serialization, protobuf admission,
  normalizer, reflective/introspection APIs, registry, transport and public
  facets for forgery or leakage, including other fresh names and raw bytes.
- Check public issuer operations against unauthorized debit and confused
  deputy histories, including concurrent requests and lost replies.
- Reserve-only operation, destination/amount validation and no general vault
  or mint authority; preserve backing and per-operation settlement refinement.
- Demonstrate negative controls against actual runtime, not merely model
  assumptions; compare implementation footprint with conservative design.

Disposition: candidate to investigate; **not qualified**. No runtime patch,
external review, consensus change or security guarantee is claimed.
