"""Build a decision-only amendment against the pinned upstream sources."""
from pathlib import Path
from difflib import unified_diff
import sys
upstream=Path(sys.argv[1]); here=Path(__file__).parent
src=(here.parent/"formal/AmountSpikeExtended.lean").read_text()
src=src.replace("namespace ERTP758","namespace Rchain\nnamespace Amount").replace("end ERTP758","end Amount\nend Rchain")
src=src.replace("structure AmountAlgebra (V : Type) where","class AmountAlgebra (V : Type) where")
src=src.replace("def natAlgebra : AmountAlgebra Nat where","instance natAlgebra : AmountAlgebra Nat where")
src=src.replace("   The algebra is total; the public machine interface is partial.","   Proposed in-place Law 129 amendment, pending recorded decision.\n   The algebra is total; the public machine interface is partial.")
extra=r'''
/-- The claim is inhabitation, the fixed-brand lift, and the interface boundary;
    the class definition by itself is not a theorem. -/
def law129_statement : Prop :=
  Nonempty (AmountAlgebra Nat) ∧
  (∀ b : Nat, Nonempty (AmountAlgebra (Branded Nat Nat b))) ∧
  (∀ x y : Nat, ge natAlgebra x y ↔ y ≤ x) ∧
  (∀ (brand : Nat) (a b : Amount),
    (a.brand ≠ brand ∨ b.brand ≠ brand) → checkedAdd brand a b = none) ∧
  (∀ s : Totals, Reachable s → Valid s)

def law129_mutant : Prop :=
  ∃ (brand : Nat) (a b : Amount),
    (a.brand ≠ brand ∨ b.brand ≠ brand) ∧ checkedAdd brand a b ≠ none

theorem law129_falsifier : ¬ law129_mutant := by
  rintro ⟨brand,a,b,h,hn⟩
  exact hn (foreign_brand_refusal brand a b h)

theorem law129 : law129_statement := by
  refine ⟨⟨natAlgebra⟩, ?_, nat_order, foreign_brand_refusal, ?_⟩
  · intro b
    exact ⟨brandedAlgebra b natAlgebra⟩
  · intro s h
    exact reachable_valid h

/-- A deliberately guard-free interface on the same two Nat values. -/
def uncheckedAdd (a b : Amount) : Option Nat := some (a.value+b.value)

theorem foreign_brand_negative_control :
    checkedAdd 0 ⟨0,1⟩ ⟨1,1⟩ = none ∧
    uncheckedAdd ⟨0,1⟩ ⟨1,1⟩ = some 2 := by decide

#print axioms law129
#print axioms law129_falsifier
#print axioms foreign_brand_negative_control

'''
src=src.replace("#print axioms ge_refl",extra+"#print axioms ge_refl")
row=r'''  { number := 129, layer := "Rholang",
    statement := "**Every well-behaved issuer's amount math is a cancellative, conical commutative monoid per brand.** The algebraic order is defined by an additive difference, unique by cancellation. Genesis nat values inhabit the algebra; a fixed-brand copy inherits it. Foreign brands and unrepresentable machine amounts are refused at the interface. The abstract Nat issuer preserves aggregate supply and its i64 bound.",
    status := .provedModel,
    formal := `Rchain.Amount.law129_statement,
    mutant := `Rchain.Amount.law129_mutant,
    falsifier := `Rchain.Amount.law129_falsifier,
    declarations := [`Rchain.Amount.AmountAlgebra, `Rchain.Amount.ge,
      `Rchain.Amount.ge_refl, `Rchain.Amount.ge_trans, `Rchain.Amount.ge_antisymm,
      `Rchain.Amount.zero_le, `Rchain.Amount.difference_unique,
      `Rchain.Amount.natAlgebra, `Rchain.Amount.nat_order,
      `Rchain.Amount.Branded, `Rchain.Amount.brandedAlgebra,
      `Rchain.Amount.checkedAdd, `Rchain.Amount.foreign_brand_refusal,
      `Rchain.Amount.checked_add_exact, `Rchain.Amount.checked_add_overflow,
      `Rchain.Amount.Valid, `Rchain.Amount.Step, `Rchain.Amount.Reachable,
      `Rchain.Amount.step_valid, `Rchain.Amount.reachable_valid,
      `Rchain.Amount.reachable_holdings_bound, `Rchain.Amount.disjoint_sum_bound,
      `Rchain.Amount.law129_statement, `Rchain.Amount.law129_mutant,
      `Rchain.Amount.law129_falsifier, `Rchain.Amount.law129,
      `Rchain.Amount.foreign_brand_negative_control],
    axioms := [],
    rust := ["casper/src/genesis/resources/ERTP.rho"],
    rustWitness := [
      "casper/tests/ertp.rs:an_issuer_burns_a_payment_and_is_live_follows_the_ledger",
      "casper/tests/ertp.rs:a_named_kit_answers_its_name_kind_issuer_brand_and_receive_facet",
      "casper/tests/ertp.rs:an_unsupported_asset_kind_is_refused_by_name",
      "casper/tests/ertp.rs:a_payment_of_one_brand_is_refused_by_another_brands_purse_and_survives_it",
      "casper/tests/ertp.rs:amount_math_refuses_what_the_ledger_could_not_hold",
      "casper/tests/ertp.rs:nat_kit_caps_total_supply_and_releases_capacity_only_after_burn"],
    witness := [`Rchain.Amount.law129, `Rchain.Amount.law129_falsifier,
      `Rchain.Amount.foreign_brand_negative_control, `Rchain.Amount.ge_antisymm,
      `Rchain.Amount.difference_unique, `Rchain.Amount.reachable_valid,
      `Rchain.Amount.checked_add_exact, `Rchain.Amount.checked_add_overflow],
    falsifiable := "A foreign-brand pair must be refused. The guard-free negative control adds it instead; law129_falsifier excludes any such accepted pair in the checked interface.",
    note := "Proposed #758 amendment, pending the recorded Agoric-exception decision. Nat is the genesis instance; set and copyBag are deferred to later issuer kits. Total mathematical addition is distinct from partial machine operations. The supply invariant is proved over abstract transitions. The runtime witness map is not a conformance corpus or a proof of canonical encoding, unique capability identity, committed-state projection, distributed merge or REV backing. The eight-method provisional native boundary remains an open decision." },'''
patches=[]
for rel,new in [("spec/Rchain/Amount.lean",src),("spec/Rchain/Laws/Chunk09.lean",None)]:
    old=(upstream/rel).read_text()
    if new is None:
        start=old.index('  { number := 129, layer := "Rholang",')
        end=old.index('\n]',start)
        assert old[start:end].rstrip().endswith('},')
        new=old[:start]+row+old[end:]
    patches.append('diff --git a/'+rel+' b/'+rel+'\n'+''.join(unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+rel,tofile='b/'+rel)))
(here/"law129-proposed.patch").write_text(''.join(patches))
