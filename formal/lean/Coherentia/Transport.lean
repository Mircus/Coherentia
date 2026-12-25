import Coherentia.Core

namespace Coherentia

/-- Only evidence and budget may grow. The model and the goals stay fixed. -/
def Extends (c d : Context) : Prop :=
  (∀ e ∈ c.accepted, e ∈ d.accepted) ∧ c.budget ≤ d.budget

theorem support_mono {c d : Context} (h : Extends c d) (a : Decision)
    (ok : locallySupported c a = true) : locallySupported d a = true := by
  simp only [locallySupported, List.any_eq_true, List.all_eq_true, List.contains_iff] at *
  obtain ⟨w, hw, he⟩ := ok
  exact ⟨w, hw, fun e em => h.1 e (he e em)⟩

theorem runFrom_mono {c d : Context} (h : Extends c d) (m : Model)
    (p : History) (fs : Facts) (n : Nat) (out : Facts × Nat)
    (ok : runFrom m (some c) fs n p = some out) :
    runFrom m (some d) fs n p = some out := by
  induction p generalizing fs n with
  | nil => exact ok
  | cons x xs ih =>
    cases ha : m.find x with
    | none => simp [runFrom, ha] at ok
    | some a =>
      cases hs : locallySupported c a with
      | false => simp [runFrom, ha, hs] at ok
      | true =>
        have hd := support_mono h a hs
        cases hp : satisfies fs a.pre with
        | false => simp [runFrom, ha, hp] at ok
        | true =>
          simp [runFrom, ha, hs, hp] at ok
          simp [runFrom, ha, hd, hp]
          exact ih _ _ ok

theorem admissible_mono {c d : Context} (h : Extends c d) (m : Model)
    (p : History) (ok : admissible m c p = true) : admissible m d p = true := by
  unfold admissible at *
  cases hr : run m (some c) p with
  | none => simp [hr] at ok
  | some out =>
    have hs : run m (some d) p = some out := by
      unfold run at *
      split at hr
      next hp =>
        rw [if_pos hp]
        exact runFrom_mono h m p _ _ _ hr
      next => contradiction
    simp [hr] at ok
    simp [hs]
    exact ⟨ok.1, Nat.le_trans ok.2 h.2⟩

theorem transport {c d : Context} {m : Model} {p q : History} {s : List Nat}
    (h : Extends c d) (valid : contextOK m d = true)
    (ok : checkCoherence m c p q s = true) :
    checkCoherence m d p q s = true := by
  simp only [checkCoherence, Bool.and_eq_true] at ok ⊢
  exact ⟨⟨⟨valid, ok.1.1.2⟩, admissible_mono h m p ok.1.2⟩, admissible_mono h m q ok.2⟩

theorem repair_transport {c d : Context} {m : Model} {p q u v : History}
    {moves : List (String × String)} {swaps : List Nat}
    (h : Extends c d) (valid : contextOK m d = true)
    (ok : checkRepair m c p q u v moves swaps = true) :
    checkRepair m d p q u v moves swaps = true := by
  simp only [checkRepair, Bool.and_eq_true] at ok ⊢
  exact ⟨⟨transport h valid ok.1.1, ok.1.2⟩, ok.2⟩

end Coherentia
