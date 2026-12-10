import Lean

/- Aggregate accounting over mathematical integers, not machine integers.
   A transition is a complete abstract effect, not an asserted runtime COMM. -/
namespace RevSettlement

structure Ledger where
  r : Int
  s : Int
  f : Int
  p : Int

def margin (x : Ledger) : Int := x.r - (x.s + x.f + x.p)

def Safe (x : Ledger) : Prop :=
  0 ≤ x.r ∧ 0 ≤ x.s ∧ 0 ≤ x.f ∧ 0 ≤ x.p ∧ 0 ≤ margin x

inductive Step : Ledger → Ledger → Prop where
  | fund (x : Ledger) (a : Int) (h : 0 ≤ a) :
      Step x { x with r := x.r + a, f := x.f + a }
  | credit (x : Ledger) (a : Int) (h : 0 ≤ a) (hf : a ≤ x.f) :
      Step x { x with s := x.s + a, f := x.f - a }
  | reserve (x : Ledger) (a : Int) (h : 0 ≤ a) (hs : a ≤ x.s) :
      Step x { x with s := x.s - a, p := x.p + a }
  | pay (x : Ledger) (a : Int) (h : 0 ≤ a) (hp : a ≤ x.p)
      (hr : a ≤ x.r) :
      Step x { x with r := x.r - a, p := x.p - a }
  | refuse (x : Ledger) (a : Int) (h : 0 ≤ a) (hp : a ≤ x.p) :
      Step x { x with s := x.s + a, p := x.p - a }

theorem step_margin {x y : Ledger} (h : Step x y) :
    margin y = margin x := by
  cases h <;> simp [margin] <;> omega

theorem step_safe {x y : Ledger} (h : Step x y) (hx : Safe x) :
    Safe y := by
  rcases hx with ⟨hr, hs, hf, hp, hm⟩
  unfold margin at hm
  cases h <;> simp [Safe, margin] <;> omega

inductive Reachable (initial : Ledger) : Ledger → Prop where
  | init : Reachable initial initial
  | next {x y : Ledger} : Reachable initial x → Step x y → Reachable initial y

theorem reachable_safe {initial x : Ledger} (h0 : Safe initial)
    (h : Reachable initial x) : Safe x := by
  induction h with
  | init => exact h0
  | next _ step ih => exact step_safe step ih

theorem reachable_margin {initial x : Ledger} (h : Reachable initial x) :
    margin x = margin initial := by
  induction h with
  | init => rfl
  | next _ step ih => exact (step_margin step).trans ih

theorem payout_first_negative (r s a : Int) (eq : r = s) (pos : 0 < a) :
    r - a - s < 0 := by omega

theorem debit_first_nonnegative (r s a : Int) (backed : s ≤ r)
    (pos : 0 ≤ a) (_held : a ≤ s) :
    0 ≤ r - (s - a) := by omega

theorem supply_not_closure (m : Int) (h : 0 < m) :
    0 ≤ (0 : Int) ∧ (0 : Int) ≤ m ∧ m + m > m := by omega

#print axioms reachable_safe
#print axioms reachable_margin
#print axioms payout_first_negative
end RevSettlement
