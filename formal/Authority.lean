import Lean

namespace RevAuthority

/- A bearer-capability abstraction. Holder is a ghost provenance label,
   not an authenticated deployer ID. The bootstrap and no-forgery assumptions
   are explicit; this is not a theorem about Rholang normalization. -/
inductive Phase where
  | before | sealed
  deriving DecidableEq

inductive Holder where
  | issuer | external
  deriving DecidableEq

inductive Credential where
  | redemptionName | otherName | publicBytes | publicIdentity | publicUrn
  deriving DecidableEq

inductive Operation where
  | redeem | mint | generalVault
  deriving DecidableEq

structure State where
  phase : Phase
  issuerHas : Bool
  externalHas : Bool

def initial : State := ⟨.before, false, false⟩

def Holds (s : State) (h : Holder) : Prop :=
  match h with
  | .issuer => s.issuerHas = true
  | .external => s.externalHas = true

def Accept (s : State) (h : Holder) (c : Credential) (op : Operation) : Prop :=
  s.phase = .sealed ∧ Holds s h ∧ c = .redemptionName ∧ op = .redeem

def Confined (s : State) : Prop :=
  s.externalHas = false ∧
    (s.phase = .sealed ↔ s.issuerHas = true)

/- Installation is a trusted host transition, not a public message.
   Observe covers public information and ordinary public requests, which
   cannot create or export the designated capability under this model. -/
inductive Step : State → State → Prop where
  | install : Step initial ⟨.sealed, true, false⟩
  | observe (s : State) : Step s s

inductive Reachable : State → Prop where
  | start : Reachable initial
  | next {s t : State} : Reachable s → Step s t → Reachable t

theorem initial_confined : Confined initial := by
  simp [Confined, initial]

theorem confined_step {s t : State} (h : Step s t) (hs : Confined s) :
    Confined t := by
  cases h with
  | install => simp [Confined]
  | observe => exact hs

theorem reachable_confined {s : State} (h : Reachable s) :
    Confined s := by
  induction h with
  | start => exact initial_confined
  | next _ step ih => exact confined_step step ih

theorem external_cannot_redeem {s : State} (h : Reachable s)
    (c : Credential) (op : Operation) : ¬ Accept s .external c op := by
  intro ha
  have hn := (reachable_confined h).1
  have hy : s.externalHas = true := ha.2.1
  simp [hn] at hy

theorem bytes_are_not_authority (s : State) (h : Holder) (op : Operation) :
    ¬ Accept s h .publicBytes op := by
  simp [Accept]

theorem identity_is_not_authority (s : State) (h : Holder) (op : Operation) :
    ¬ Accept s h .publicIdentity op := by
  simp [Accept]

theorem other_name_is_not_authority (s : State) (h : Holder) (op : Operation) :
    ¬ Accept s h .otherName op := by
  simp [Accept]

theorem redemption_grant_cannot_mint (s : State) (h : Holder) (c : Credential) :
    ¬ Accept s h c .mint := by
  simp [Accept]

theorem redemption_grant_cannot_access_general_vault
    (s : State) (h : Holder) (c : Credential) :
    ¬ Accept s h c .generalVault := by
  simp [Accept]

theorem sealed_issuer_can_redeem {s : State} (h : Reachable s)
    (hp : s.phase = .sealed) : Accept s .issuer .redemptionName .redeem := by
  exact ⟨hp, (reachable_confined h).2.mp hp, rfl, rfl⟩

#print axioms reachable_confined
#print axioms external_cannot_redeem
#print axioms sealed_issuer_can_redeem
end RevAuthority
