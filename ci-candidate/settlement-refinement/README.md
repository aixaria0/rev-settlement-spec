# Formal backing and settlement refinement

Standalone Lean 4.12.0 research evidence, following representation contract
4bbbf42905e83719396c583b6dbc54e901899c49. The earlier formal/Settlement.lean
aggregate model is extended here with external vault total E and an explicit
conditional committed-history simulation interface.

Six abstract transitions preserve nonnegative balances, backing margin
R-S-F-P and closed native total R+E. Ten theorems establish single-step,
path and conditional history properties. The checked log records standard
Lean axioms only; no sorryAx. Observation is modeled as stuttering.

The Refinement structure requires a projection and simulation of every
concrete committed step into a complete abstract step. No Rholo inhabitant
is supplied. In particular the restore constructor models only a permitted
restoration, not proof of definitive refusal; operation identity, authority,
durable outcomes, bounded machine arithmetic, real storage decoding and
distributed merge remain separate obligations. The model assumes a closed
native accounting domain, no external fees or unsolicited transfers.
The prior payment and authority models remain separate evidence.

Reproduce: lean ci-candidate/settlement-refinement/Projection.lean
with Lean 4.12.0. The log was generated on aarch64 Ubuntu under Termux.
No official law, runtime, PR #759 or deployed state changed. No maintainer
choice of holding representation is implied.
