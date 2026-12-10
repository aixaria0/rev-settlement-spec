# #758 cross-layer refinement obligations

Pinned upstream: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e
Bucketed runtime evidence: 7585b86083d7433ede9c944eaa21673a1621be1e
CI: https://github.com/aixaria0/rev-settlement-spec/actions/runs/48547473553

The five Lean files are standalone decision-spike evidence, not modifications
to Rchain/Amount.lean, Law 129 or the official law register.

| Obligation | Formal evidence | Runtime evidence | Remaining bridge |
| --- | --- | --- | --- |
| Nat algebra and brand domain | AmountSpikeExtended: natAlgebra, brandedAlgebra, foreign_brand_refusal | cross-brand and named kit tests | canonical encoding and capability identity |
| Supply and representable holdings | reachable_valid, disjoint_sum_bound | nat_kit_caps_total_supply_and_releases_capacity_only_after_burn | decoded aggregate equals real holding sum |
| Bucket accounting | BucketRefinement.project_step, step_preserves_bound | narrowed suite and bounded growth | selected bucket, disjointness and deterministic routing |
| Payment at-most-once | PaymentSpike: at_most_one_credit, spent_absorbing | a_payment_is_spent_by_its_first_deposit; nat_zero_payment_is_consumed_once | unique committed effect, not merely observed replies |
| REV backing | RevBoundary: reachable_safe, disjoint_rev_add_exact | rev_supply_is_conserved_and_the_float_is_backed | complete committed-state projection, not keyed reads alone |
| Settlement closure | SettlementSpike: reachable_safe; PaymentSpike: no_double_settlement | rev_is_funded_from_a_vault_and_redeemed_back_to_one | durable outcome vs observation, atomic commit and recovery |
| Committed history | BucketRefinement.history_valid, history_holdings_bound | nat_issuer_roots_and_observations_survive_replay_and_reset | distributed merge, committed-step simulation |

The selected-bucket abstraction sums one bucket and all remaining buckets.
Its transition simulation is proved for the mathematical Slice relation.
The RuntimeWitness structure explicitly requires an aggregate projection
and a proof that every committed runtime transition maps to an abstract
step. No inhabitant of that structure for Rholo is provided. A transition
may change the selected bucket; the aggregate projection must stay consistent.
Map domains, identity uniqueness, spent tombstone monotonicity, serialization,
and the concrete RSpace COMM/commit boundary require separate arguments.

The REV aggregate model is distinct from the more general reserve/floating/
pending settlement model; neither is asserted to be the exact node projection.
Ordinary observation, evaluation success and committed effects are different.
The actual distributed ERTP merge test and official law emission remain open.

Lean 4.12.0 local checks compile five files and audit 31 declarations.
Standard Lean axioms propext, Quot.sound and Classical.choice may appear.
No sorryAx was observed in the printed declaration dependencies.
The formal CI repeats the checks independently and rejects any sorryAx,
unknown axiom dependency, warning or incomplete count.
