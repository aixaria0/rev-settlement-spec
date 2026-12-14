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
    (pos : 0 ≤ a) (held : a ≤ s) :
    0 ≤ r - (s - a) := by omega

theorem supply_not_closure (m : Int) (h : 0 < m) :
    0 ≤ (0 : Int) ∧ (0 : Int) ≤ m ∧ m + m > m := by omega

#print axioms reachable_safe
#print axioms reachable_margin
#print axioms payout_first_negative
end RevSettlement

namespace RevSettlement.Pooled

-- One selected purse, all other purses, and the total of live payments.
-- Pending credits and reserved payouts are disjoint from those three buckets.
structure Book where
  reserve : Nat
  purse : Nat
  others : Nat
  live : Nat
  funding : Nat
  payout : Nat

def project (x : Book) : Ledger :=
  ⟨x.reserve, ↑(x.purse + x.others + x.live), x.funding, x.payout⟩

-- These are committed effects. Payment identity and caller authority are
-- separate obligations. A timeout alone cannot authorize a refund.
inductive Move : Book → Book → Prop where
  | fund (x : Book) (a : Nat) :
      Move x { x with reserve := x.reserve + a, funding := x.funding + a }
  | credit (x : Book) (a : Nat) (h : a ≤ x.funding) :
      Move x { x with funding := x.funding - a, purse := x.purse + a }
  | withdraw (x : Book) (a : Nat) (h : a ≤ x.purse) :
      Move x { x with purse := x.purse - a, live := x.live + a }
  | deposit (x : Book) (a : Nat) (h : a ≤ x.live) :
      Move x { x with live := x.live - a, purse := x.purse + a }
  | selectPurse (x : Book) (a : Nat) (h : a ≤ x.others) :
      Move x { x with purse := a, others := x.purse + (x.others - a) }
  | earmark (x : Book) (a : Nat) (h : a ≤ x.purse) :
      Move x { x with purse := x.purse - a, payout := x.payout + a }
  | pay (x : Book) (a : Nat) (h : a ≤ x.payout) (hr : a ≤ x.reserve) :
      Move x { x with reserve := x.reserve - a, payout := x.payout - a }
  | refund (x : Book) (a : Nat) (h : a ≤ x.payout) :
      Move x { x with payout := x.payout - a, purse := x.purse + a }
  | observe (x : Book) : Move x x

theorem simulation {x y : Book} (m : Move x y) :
    project y = project x ∨ Step (project x) (project y) := by
  cases m with
  | fund a =>
    right
    simpa [project] using Step.fund (project x) (↑a) (by omega)
  | credit a h =>
    right
    have e : project { x with funding := x.funding - a, purse := x.purse + a } =
        { project x with s := (project x).s + a, f := (project x).f - a } := by
      simp [project] <;> omega
    rw [e]
    exact Step.credit _ _ (by omega) (by simp [project] <;> omega)
  | withdraw a h => left; simp [project] <;> omega
  | deposit a h => left; simp [project] <;> omega
  | selectPurse a h => left; simp [project] <;> omega
  | earmark a h =>
    right
    have e : project { x with purse := x.purse - a, payout := x.payout + a } =
        { project x with s := (project x).s - a, p := (project x).p + a } := by
      simp [project] <;> omega
    rw [e]
    exact Step.reserve _ _ (by omega) (by simp [project] <;> omega)
  | pay a h hr =>
    right
    simpa [project, Int.ofNat_sub h, Int.ofNat_sub hr] using
      Step.pay (project x) (↑a) (by omega) (by simp [project] <;> omega) (by simp [project] <;> omega)
  | refund a h =>
    right
    have e : project { x with payout := x.payout - a, purse := x.purse + a } =
        { project x with s := (project x).s + a, p := (project x).p - a } := by
      simp [project] <;> omega
    rw [e]
    exact Step.refuse _ _ (by omega) (by simp [project] <;> omega)
  | observe => exact Or.inl rfl

inductive History (start : Book) : Book → Prop where
  | init : History start start
  | next {x y : Book} : History start x → Move x y → History start y

theorem refinement {x y : Book} (h : History x y) :
    Reachable (project x) (project y) := by
  induction h with
  | init => exact .init
  | next _ m ih =>
    rcases simulation m with e | step
    · rw [e]; exact ih
    · exact .next ih step

theorem backing {x y : Book} (h : History x y) (hx : Safe (project x)) :
    y.purse + y.others + y.live + y.funding + y.payout ≤ y.reserve ∧
    margin (project y) = margin (project x) := by
  have path := refinement h
  refine ⟨?_, reachable_margin path⟩
  have safe := reachable_safe hx path
  simp [Safe, margin, project] at safe
  omega

-- With 6 in a purse and 4 in flight, crediting another 4 while retaining
-- the payment preserves a purse-only check but breaks full backing.
example : 6 + 4 ≤ (10 : Nat) ∧ ¬ Safe (project ⟨10, 6, 4, 4, 0, 0⟩) := by
  simp [Safe, margin, project]

#print axioms simulation
#print axioms refinement
#print axioms backing
end RevSettlement.Pooled
