import Lean

/- Local decision spike for #758. Not a replacement for the law register.
   The algebra is total; the public machine interface is partial.
   No runtime refinement, canonical encoding or capability theorem is claimed. -/
set_option autoImplicit false
namespace ERTP758

structure AmountAlgebra (V : Type) where
  zero : V
  add : V → V → V
  assoc : ∀ a b c, add (add a b) c = add a (add b c)
  comm : ∀ a b, add a b = add b a
  identity : ∀ a, add a zero = a
  cancel : ∀ a b c, add a b = add a c → b = c
  conical : ∀ a b, add a b = zero → a = zero ∧ b = zero

def ge {V : Type} (A : AmountAlgebra V) (x y : V) : Prop :=
  ∃ d, x = A.add y d

theorem ge_refl {V : Type} (A : AmountAlgebra V) (x : V) : ge A x x :=
  ⟨A.zero, (A.identity x).symm⟩

theorem ge_trans {V : Type} (A : AmountAlgebra V) {x y z : V}
    (hxy : ge A x y) (hyz : ge A y z) : ge A x z := by
  obtain ⟨d, hd⟩ := hxy
  obtain ⟨e, he⟩ := hyz
  exact ⟨A.add e d, by rw [hd, he, A.assoc]⟩

theorem ge_antisymm {V : Type} (A : AmountAlgebra V) {x y : V}
    (hxy : ge A x y) (hyx : ge A y x) : x = y := by
  obtain ⟨d, hd⟩ := hxy
  obtain ⟨e, he⟩ := hyx
  have h : A.add y A.zero = A.add y (A.add d e) := by
    calc
      A.add y A.zero = y := A.identity y
      _ = A.add x e := he
      _ = A.add (A.add y d) e := by rw [hd]
      _ = A.add y (A.add d e) := A.assoc y d e
  have hz := A.cancel y A.zero (A.add d e) h
  have hd0 := (A.conical d e hz.symm).1
  rw [hd, hd0, A.identity]

theorem difference_unique {V : Type} (A : AmountAlgebra V) {x y d e : V}
    (hd : x = A.add y d) (he : x = A.add y e) : d = e :=
  A.cancel y d e (hd.symm.trans he)

def natAlgebra : AmountAlgebra Nat where
  zero := 0
  add := Nat.add
  assoc := Nat.add_assoc
  comm := Nat.add_comm
  identity := Nat.add_zero
  cancel := by
    intro a b c h
    change a + b = a + c at h
    omega
  conical := by
    intro a b h
    change a + b = 0 at h
    change a = 0 ∧ b = 0
    constructor <;> omega

theorem nat_order (x y : Nat) : ge natAlgebra x y ↔ y ≤ x := by
  constructor
  · rintro ⟨d, hd⟩
    change x = y + d at hd
    omega
  · intro h
    exact ⟨x-y, by change x = y + (x-y); omega⟩

theorem zero_le {V : Type} (A : AmountAlgebra V) (x : V) :
    ge A x A.zero := by
  refine ⟨x, ?_⟩
  rw [A.comm A.zero x, A.identity]

-- One fixed brand is a type index. Cross-brand requests are checked at ingress,
-- not made into a partial addition on the algebra.
structure Branded (B V : Type) (b : B) where
  value : V

def brandedAlgebra {B V : Type} (b : B) (A : AmountAlgebra V) :
    AmountAlgebra (Branded B V b) where
  zero := ⟨A.zero⟩
  add := fun a c => ⟨A.add a.value c.value⟩
  assoc := by
    intro a c d
    cases a; cases c; cases d
    simp only
    rw [A.assoc]
  comm := by
    intro a c
    cases a; cases c
    simp only
    rw [A.comm]
  identity := by
    intro a
    cases a
    simp only
    rw [A.identity]
  cancel := by
    intro a c d h
    cases c; cases d
    have hv := congrArg Branded.value h
    congr
    exact A.cancel a.value _ _ hv
  conical := by
    intro a c h
    have hv := congrArg Branded.value h
    obtain ⟨ha, hc⟩ := A.conical a.value c.value hv
    constructor
    · cases a
      congr
    · cases c
      congr

def maxI64 : Nat := 9223372036854775807

structure Amount where
  brand : Nat
  value : Nat

def checkedAdd (brand : Nat) (a b : Amount) : Option Nat :=
  if a.brand = brand ∧ b.brand = brand ∧ a.value ≤ maxI64 ∧
      b.value ≤ maxI64 ∧ a.value + b.value ≤ maxI64
  then some (a.value + b.value) else none

theorem foreign_brand_refusal (brand : Nat) (a b : Amount)
    (h : a.brand ≠ brand ∨ b.brand ≠ brand) :
    checkedAdd brand a b = none := by
  rcases h with h | h <;> simp [checkedAdd, h]

theorem checked_add_exact (brand : Nat) (a b : Amount)
    (ha : a.brand = brand) (hb : b.brand = brand)
    (h : a.value + b.value ≤ maxI64) :
    checkedAdd brand a b = some (a.value + b.value) := by
  have h1 : a.value ≤ maxI64 := by omega
  have h2 : b.value ≤ maxI64 := by omega
  simp [checkedAdd, ha, hb, h1, h2, h]

theorem checked_add_overflow (brand : Nat) (a b : Amount)
    (h : maxI64 < a.value + b.value) : checkedAdd brand a b = none := by
  simp [checkedAdd, Nat.not_le.mpr h]

-- Aggregate accounting projection only; individual identity/liveness is separate.
structure Totals where
  supply : Nat
  purse : Nat
  payment : Nat

def Valid (s : Totals) : Prop :=
  s.supply = s.purse + s.payment ∧ s.supply ≤ maxI64

inductive Step : Totals → Totals → Prop where
  | mint (s : Totals) (a : Nat) (h : s.supply + a ≤ maxI64) :
      Step s ⟨s.supply+a,s.purse,s.payment+a⟩
  | burn (s : Totals) (a : Nat) (h : a ≤ s.payment) :
      Step s ⟨s.supply-a,s.purse,s.payment-a⟩
  | deposit (s : Totals) (a : Nat) (h : a ≤ s.payment) :
      Step s ⟨s.supply,s.purse+a,s.payment-a⟩
  | withdraw (s : Totals) (a : Nat) (h : a ≤ s.purse) :
      Step s ⟨s.supply,s.purse-a,s.payment+a⟩
  | stutter (s : Totals) : Step s s

theorem step_valid {s t : Totals} (h : Step s t) (hs : Valid s) : Valid t := by
  cases h <;> simp [Valid] at * <;> omega

inductive Reachable : Totals → Prop where
  | initial : Reachable ⟨0,0,0⟩
  | next {s t : Totals} : Reachable s → Step s t → Reachable t

theorem reachable_valid {s : Totals} (h : Reachable s) : Valid s := by
  induction h with
  | initial => simp [Valid, maxI64]
  | next _ step ih => exact step_valid step ih

theorem reachable_holdings_bound {s : Totals} (h : Reachable s) :
    s.purse + s.payment ≤ maxI64 := by
  obtain ⟨he, hb⟩ := reachable_valid h
  omega

-- A pair of disjoint holdings is bounded by the total; disjointness is a
-- refinement premise, not implied merely by both amounts having a brand.
theorem disjoint_sum_bound {s : Totals} (h : Reachable s) (a b : Nat)
    (disjointBound : a + b ≤ s.purse + s.payment) :
    a+b ≤ maxI64 :=
  Nat.le_trans disjointBound (reachable_holdings_bound h)

#print axioms ge_refl
#print axioms ge_trans
#print axioms zero_le
#print axioms natAlgebra
#print axioms brandedAlgebra
#print axioms step_valid
#print axioms reachable_holdings_bound
#print axioms ge_antisymm
#print axioms difference_unique
#print axioms nat_order
#print axioms foreign_brand_refusal
#print axioms checked_add_exact
#print axioms checked_add_overflow
#print axioms reachable_valid
#print axioms disjoint_sum_bound
end ERTP758
