import AmountSpikeExtended

set_option autoImplicit false
namespace BucketRefinement

-- A single selected bucket and the aggregate of the other buckets.
-- This models one atomic abstract transition, not the hash/router or RSpace.
structure Slice where
  supply : Nat
  purse : Nat
  selected : Nat
  rest : Nat

def project (s : Slice) : ERTP758.Totals :=
  ⟨s.supply, s.purse, s.selected + s.rest⟩

inductive Step : Slice → Slice → Prop where
  | mint (s : Slice) (a : Nat) (h : s.supply + a ≤ ERTP758.maxI64) :
      Step s ⟨s.supply+a, s.purse, s.selected+a, s.rest⟩
  | deposit (s : Slice) (a : Nat) (h : a ≤ s.selected) :
      Step s ⟨s.supply, s.purse+a, s.selected-a, s.rest⟩
  | withdraw (s : Slice) (a : Nat) (h : a ≤ s.purse) :
      Step s ⟨s.supply, s.purse-a, s.selected+a, s.rest⟩
  | burn (s : Slice) (a : Nat) (h : a ≤ s.selected) :
      Step s ⟨s.supply-a, s.purse, s.selected-a, s.rest⟩
  | refusal (s : Slice) : Step s s

theorem project_step {s t : Slice} (h : Step s t) :
    ERTP758.Step (project s) (project t) := by
  cases h with
  | mint a h =>
    have e : project ⟨s.supply+a,s.purse,s.selected+a,s.rest⟩ =
        ⟨(project s).supply+a,(project s).purse,(project s).payment+a⟩ := by
      simp [project] <;> omega
    rw [e]
    exact ERTP758.Step.mint (project s) a h
  | deposit a h =>
    have e : project ⟨s.supply,s.purse+a,s.selected-a,s.rest⟩ =
        ⟨(project s).supply,(project s).purse+a,(project s).payment-a⟩ := by
      simp [project] <;> omega
    rw [e]
    exact ERTP758.Step.deposit (project s) a (by simp [project]; omega)
  | withdraw a h =>
    have e : project ⟨s.supply,s.purse-a,s.selected+a,s.rest⟩ =
        ⟨(project s).supply,(project s).purse-a,(project s).payment+a⟩ := by
      simp [project] <;> omega
    rw [e]
    exact ERTP758.Step.withdraw (project s) a h
  | burn a h =>
    have e : project ⟨s.supply-a,s.purse,s.selected-a,s.rest⟩ =
        ⟨(project s).supply-a,(project s).purse,(project s).payment-a⟩ := by
      simp [project] <;> omega
    rw [e]
    exact ERTP758.Step.burn (project s) a (by simp [project]; omega)
  | refusal => exact ERTP758.Step.stutter (project s)

theorem step_preserves_bound {s t : Slice} (h : Step s t)
    (hs : ERTP758.Valid (project s)) : ERTP758.Valid (project t) :=
  ERTP758.step_valid (project_step h) hs

-- The chosen slice may change between transitions. A full runtime projection
-- must independently establish that each committed transition simulates Step
-- at the aggregate level, including any change in the selected bucket.
structure RuntimeWitness (R : Type) where
  aggregate : R → ERTP758.Totals
  committed : R → R → Prop
  simulates : ∀ x y, committed x y → ERTP758.Step (aggregate x) (aggregate y)

inductive History {R : Type} (w : RuntimeWitness R) : R → R → Prop where
  | nil (x : R) : History w x x
  | next {x y z : R} : History w x y → w.committed y z → History w x z

theorem history_valid {R : Type} (w : RuntimeWitness R) {x y : R}
    (h : History w x y) (hx : ERTP758.Valid (w.aggregate x)) :
    ERTP758.Valid (w.aggregate y) := by
  induction h with
  | nil => exact hx
  | next _ step ih => exact ERTP758.step_valid (w.simulates _ _ step) ih

theorem history_holdings_bound {R : Type} (w : RuntimeWitness R) {x y : R}
    (h : History w x y) (hx : ERTP758.Valid (w.aggregate x)) :
    (w.aggregate y).purse + (w.aggregate y).payment ≤ ERTP758.maxI64 := by
  obtain ⟨he,hb⟩ := history_valid w h hx
  omega

#print axioms project_step
#print axioms step_preserves_bound
#print axioms history_valid
#print axioms history_holdings_bound
end BucketRefinement
