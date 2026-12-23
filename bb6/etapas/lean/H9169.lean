import StageReduction

/-! Escrito para el proyecto de MAR (TecNM). `StageChanges`, `Ev` y `events_unbounded` son de
fractal-geometry-explorer/busy-beaver-explorer (commit 050be45). -/

namespace H9169

open TM

/-- `StageChanges` dice exactamente: la corrida pasa por eventos en pasos arbitrariamente tardios. -/
theorem stageChanges_iff_events_unbounded :
    StageChanges ↔ ∀ k, ∃ t c, k ≤ t ∧ steps t init = some c ∧ Ev c := by
  constructor
  · exact events_unbounded
  · intro U
    refine ⟨?_, ?_⟩
    · obtain ⟨t, c, _, h, hc⟩ := U 0
      exact ⟨t, c, h, hc⟩
    · intro t BL B us z its l ht _
      obtain ⟨t', c', hk, h, hc⟩ := U (t + 1)
      refine ⟨t' - (t + 1), c', ?_, hc⟩
      have key : ∀ (a b : Nat) (x y : Config), steps a x = some y → steps (a + b) x = steps b y := by
        intro a
        induction a with
        | zero => intro b x y h; simp [steps, TM.steps] at h; subst h; simp
        | succ a ih =>
          intro b x y h
          rw [show a + 1 + b = (a + b) + 1 by omega]
          simp only [steps, TM.steps] at h ⊢
          cases e : TM.step trans x with
          | none => rw [e] at h; cases h
          | some x' => rw [e] at h; exact ih b x' y h
      rw [← key t _ _ _ ht, show t + (t' - (t + 1) + 1) = t' by omega]
      exact h

/-- Un evento: basta el patron local `0 [A 0] 1 1 0 1`, con cualquier cinta mas alla. -/
theorem ev_of_pattern (L R : Tape) :
    Ev ⟨cons false L, cons false (cons true (cons true (cons false (cons true R)))), .A⟩ :=
  ⟨L, R, [.rest], [], [], ([], []), rfl⟩

/-- Una configuracion con forma de etapa (cinta en blanco mas alla) que se detiene tras 143 pasos completos. -/
theorem event_that_halts : ∃ c : Config, Ev c ∧ Halts trans c := by
  let f : FCfg St := ⟨[false, true, false, false, true, false, false, true, true, false, true], [false, true, false, true, false, true, true, false, true], .A⟩
  refine ⟨f.toCfg, ⟨blank, blank, [.d2, .d2, .d1, .top], [true], [], ([], []), rfl⟩, ?_⟩
  have h : ((fsteps 143 f).bind fun d => if (fstep d).isNone then some d else none).isSome := by decide +kernel
  cases e : fsteps 143 f with
  | none => rw [e] at h; cases h
  | some d =>
    rw [e] at h
    have hd : fstep d = none := by
      cases g : fstep d with
      | none => rfl
      | some _ => simp [g] at h
    exact ⟨143, d.toCfg, by rw [FCfg.steps_eq]; exact congrArg _ e, by rw [FCfg.step_eq]; exact congrArg _ hd⟩

end H9169
#print axioms H9169.stageChanges_iff_events_unbounded
#print axioms H9169.not_halts_of_stage_changes
#print axioms H9169.event_that_halts
