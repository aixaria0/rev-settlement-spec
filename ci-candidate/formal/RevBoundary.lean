import Lean

/- #758 local evidence: completed abstract settlement transitions.
   The projection from native committed state is an explicit premise.
   No implementation refinement, crash atomicity or distributed merge is proved. -/
set_option autoImplicit false
namespace RevBoundary

structure Ledger where
  external : Nat
  reserve : Nat
  claims : Nat

def Safe (genesis : Nat) (s : Ledger) : Prop :=
  s.external + s.reserve = genesis ∧ s.claims ≤ s.reserve

inductive Step : Ledger → Ledger → Prop where
  | fund (s : Ledger) (a : Nat) (h : a ≤ s.external) :
    Step s ⟨s.external-a, s.reserve+a, s.claims+a⟩
  | redeem (s : Ledger) (a : Nat) (h : a ≤ s.claims) (hr : a ≤ s.reserve) :
    Step s ⟨s.external+a, s.reserve-a, s.claims-a⟩
  | donate (s : Ledger) (a : Nat) (h : a ≤ s.external) :
    Step s ⟨s.external-a, s.reserve+a, s.claims⟩
  | internalMove (s : Ledger) : Step s s
  | refusal (s : Ledger) : Step s s

theorem step_safe {g : Nat} {s t : Ledger} (h : Step s t)
    (hs : Safe g s) : Safe g t := by
  cases h <;> simp [Safe] at * <;> omega

inductive Reachable (g : Nat) : Ledger → Prop where
  | initial : Reachable g ⟨g,0,0⟩
  | next {s t : Ledger} : Reachable g s → Step s t → Reachable g t

theorem reachable_safe {g : Nat} {s : Ledger} (h : Reachable g s) : Safe g s := by
  induction h with
  | initial => simp [Safe]
  | next _ step ih => exact step_safe step ih

theorem claims_le_genesis {g : Nat} {s : Ledger} (h : Reachable g s) :
    s.claims ≤ g := by
  obtain ⟨hv,hb⟩ := reachable_safe h
  omega

def maxI64 : Nat := 9223372036854775807

def checkedAdd (a b : Nat) : Option Nat :=
  if a+b ≤ maxI64 then some (a+b) else none

theorem disjoint_rev_add_exact {g : Nat} {s : Ledger}
    (h : Reachable g s) (hg : g ≤ maxI64)
    (a b : Nat) (hd : a+b ≤ s.claims) :
    checkedAdd a b = some (a+b) := by
  have hc := claims_le_genesis h
  have hb : a+b ≤ maxI64 := by omega
  simp [checkedAdd,hb]

-- A projection from implementation snapshots must establish these independently.
structure Projection (Runtime : Type) where
  project : Runtime → Ledger
  committedStep : Runtime → Runtime → Prop
  sound : ∀ x y, committedStep x y → Step (project x) (project y)

theorem conditional_refinement {Runtime : Type} (p : Projection Runtime)
    (g : Nat) (x y : Runtime) (h : p.committedStep x y)
    (hx : Safe g (p.project x)) : Safe g (p.project y) :=
  step_safe (p.sound x y h) hx

#print axioms step_safe
#print axioms reachable_safe
#print axioms claims_le_genesis
#print axioms disjoint_rev_add_exact
#print axioms conditional_refinement
end RevBoundary
