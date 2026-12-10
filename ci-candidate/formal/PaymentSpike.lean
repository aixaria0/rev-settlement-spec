import Lean

namespace RevPayment

inductive Life where
  | fresh | live | spent
  deriving DecidableEq

structure Payment where
  life : Life
  credits : Nat

def initial : Payment := ⟨.fresh, 0⟩

def Good (p : Payment) : Prop :=
  p.credits = if p.life = .spent then 1 else 0

-- One fixed identity. A deposit consumes the linear right and credits a
-- destination in one abstract effect. Retry, refusal and observation stutter.
inductive Step : Payment → Payment → Prop where
  | issue (n : Nat) : Step ⟨.fresh, n⟩ ⟨.live, n⟩
  | consume (n : Nat) : Step ⟨.live, n⟩ ⟨.spent, n+1⟩
  | observe (p : Payment) : Step p p

theorem step_good {p q : Payment} (h : Step p q) (hp : Good p) : Good q := by
  cases h <;> simp [Good] at * <;> omega

inductive Path : Payment → Payment → Prop where
  | nil (p : Payment) : Path p p
  | next {p q r : Payment} : Path p q → Step q r → Path p r

theorem path_good {p q : Payment} (h : Path p q) (hp : Good p) : Good q := by
  induction h with
  | nil => exact hp
  | next _ step ih => exact step_good step ih

theorem at_most_one_credit {q : Payment} (h : Path initial q) : q.credits ≤ 1 := by
  have hg := path_good h (by simp [Good, initial] : Good initial)
  unfold Good at hg
  split at hg <;> omega

theorem spent_step {p q : Payment} (h : Step p q) (hp : p.life = .spent) :
    q = p := by
  cases h <;> simp_all

theorem spent_absorbing {p q : Payment} (h : Path p q) (hp : p.life = .spent) :
    q = p := by
  induction h with
  | nil => rfl
  | next _ step ih =>
    subst_vars
    exact spent_step step hp

-- Separate per-redemption identity. Unknown responses are observations, not
-- terminal outcomes. Durable paid/refused facts precede confirmation/restore.
inductive Outcome where
  | unused | pending | paid | refused | confirmed | restored
  deriving DecidableEq

structure Redemption where
  phase : Outcome
  payouts : Nat
  refunds : Nat

def start : Redemption := ⟨.unused, 0, 0⟩

def Consistent (r : Redemption) : Prop :=
  r.payouts = (if r.phase = .paid ∨ r.phase = .confirmed then 1 else 0) ∧
  r.refunds = (if r.phase = .restored then 1 else 0)

inductive RStep : Redemption → Redemption → Prop where
  | reserve (n m : Nat) : RStep ⟨.unused,n,m⟩ ⟨.pending,n,m⟩
  | settle (n m : Nat) : RStep ⟨.pending,n,m⟩ ⟨.paid,n+1,m⟩
  | refuse (n m : Nat) : RStep ⟨.pending,n,m⟩ ⟨.refused,n,m⟩
  | confirm (n m : Nat) : RStep ⟨.paid,n,m⟩ ⟨.confirmed,n,m⟩
  | restore (n m : Nat) : RStep ⟨.refused,n,m⟩ ⟨.restored,n,m+1⟩
  | unknown (r : Redemption) : RStep r r

theorem rstep_consistent {r t : Redemption} (h : RStep r t)
    (hr : Consistent r) : Consistent t := by
  cases h <;> simp [Consistent] at * <;> omega

inductive RPath : Redemption → Redemption → Prop where
  | nil (r : Redemption) : RPath r r
  | next {r t u : Redemption} : RPath r t → RStep t u → RPath r u

theorem rpath_consistent {r t : Redemption} (h : RPath r t)
    (hr : Consistent r) : Consistent t := by
  induction h with
  | nil => exact hr
  | next _ step ih => exact rstep_consistent step ih

theorem no_double_settlement {t : Redemption} (h : RPath start t) :
    t.payouts + t.refunds ≤ 1 := by
  have hg := rpath_consistent h (by simp [Consistent, start] : Consistent start)
  rcases hg with ⟨hp, hr⟩
  cases hphase : t.phase <;> simp [hphase] at hp hr <;> omega

theorem paid_cannot_restore {r t : Redemption} (h : RStep r t)
    (hp : r.phase = .paid ∨ r.phase = .confirmed) :
    t.phase = .paid ∨ t.phase = .confirmed := by
  cases h <;> simp_all

theorem paid_path_cannot_restore {r t : Redemption} (h : RPath r t)
    (hp : r.phase = .paid ∨ r.phase = .confirmed) :
    t.phase = .paid ∨ t.phase = .confirmed := by
  induction h with
  | nil => exact hp
  | next _ step ih => exact paid_cannot_restore step ih

#print axioms at_most_one_credit
#print axioms spent_absorbing
#print axioms no_double_settlement
#print axioms paid_path_cannot_restore
end RevPayment
