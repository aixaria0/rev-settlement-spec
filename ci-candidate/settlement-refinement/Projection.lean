import Lean
namespace Projection
structure Ledger where
  r : Int
  e : Int
  s : Int
  f : Int
  p : Int

def margin (x : Ledger) := x.r - x.s - x.f - x.p
def total (x : Ledger) := x.r + x.e
def Safe (x : Ledger) : Prop :=
  0 ≤ x.r ∧ 0 ≤ x.e ∧ 0 ≤ x.s ∧ 0 ≤ x.f ∧ 0 ≤ x.p ∧ 0 ≤ margin x

inductive Step : Ledger → Ledger → Prop where
  | fund (x : Ledger) (a : Int) (ha : 0 ≤ a) (he : a ≤ x.e) :
    Step x {x with r := x.r+a, e := x.e-a, f := x.f+a}
  | credit (x : Ledger) (a : Int) (ha : 0 ≤ a) (hf : a ≤ x.f) :
    Step x {x with f := x.f-a, s := x.s+a}
  | reserve (x : Ledger) (a : Int) (ha : 0 ≤ a) (hs : a ≤ x.s) :
    Step x {x with s := x.s-a, p := x.p+a}
  | pay (x : Ledger) (a : Int) (ha : 0 ≤ a) (hp : a ≤ x.p) (hr : a ≤ x.r) :
    Step x {x with p := x.p-a, r := x.r-a, e := x.e+a}
  | restore (x : Ledger) (a : Int) (ha : 0 ≤ a) (hp : a ≤ x.p) :
    Step x {x with p := x.p-a, s := x.s+a}
  | observe (x : Ledger) : Step x x

theorem step_margin {x y : Ledger} (h : Step x y) : margin y = margin x := by
  cases h <;> simp [margin] <;> omega

theorem step_total {x y : Ledger} (h : Step x y) : total y = total x := by
  cases h <;> simp [total] <;> omega

theorem step_safe {x y : Ledger} (h : Step x y) (hx : Safe x) : Safe y := by
  rcases hx with ⟨hr, he, hs, hf, hp, hm⟩
  unfold margin at hm
  cases h <;> simp [Safe, margin] <;> omega

inductive Path : Ledger → Ledger → Prop where
  | nil (x : Ledger) : Path x x
  | next {x y z : Ledger} : Path x y → Step y z → Path x z

theorem path_safe {x y : Ledger} (h : Path x y) (hx : Safe x) : Safe y := by
  induction h with
  | nil => exact hx
  | next _ step ih => exact step_safe step ih

theorem path_total {x y : Ledger} (h : Path x y) : total y = total x := by
  induction h with
  | nil => rfl
  | next _ step ih => exact (step_total step).trans ih

theorem path_margin {x y : Ledger} (h : Path x y) : margin y = margin x := by
  induction h with
  | nil => rfl
  | next _ step ih => exact (step_margin step).trans ih

-- Explicit uninhabited-by-runtime interface: concrete steps must refine
-- complete abstract effects, including observation-only stuttering.
structure Refinement (C : Type) (commit : C → C → Prop) where
  project : C → Ledger
  simulate : ∀ {x y}, commit x y → Step (project x) (project y)

inductive History {C : Type} (commit : C → C → Prop) : C → C → Prop where
  | nil (x : C) : History commit x x
  | next {x y z : C} : History commit x y → commit y z → History commit x z

theorem history_projection {C : Type} {commit : C → C → Prop}
    (w : Refinement C commit) {x y : C} (h : History commit x y) :
    Path (w.project x) (w.project y) := by
  induction h with
  | nil => exact Path.nil _
  | next _ step ih => exact Path.next ih (w.simulate step)

theorem history_safe {C : Type} {commit : C → C → Prop}
    (w : Refinement C commit) {x y : C} (h : History commit x y)
    (hx : Safe (w.project x)) : Safe (w.project y) :=
  path_safe (history_projection w h) hx

theorem history_total {C : Type} {commit : C → C → Prop}
    (w : Refinement C commit) {x y : C} (h : History commit x y) :
    total (w.project y) = total (w.project x) :=
  path_total (history_projection w h)

theorem history_margin {C : Type} {commit : C → C → Prop}
    (w : Refinement C commit) {x y : C} (h : History commit x y) :
    margin (w.project y) = margin (w.project x) :=
  path_margin (history_projection w h)

#print axioms step_margin
#print axioms step_total
#print axioms step_safe
#print axioms path_safe
#print axioms path_total
#print axioms path_margin
#print axioms history_projection
#print axioms history_safe
#print axioms history_total
#print axioms history_margin
end Projection
