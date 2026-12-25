import MarVentana

/-! Proyecto de MAR (TecNM), con Claude.
**Un P2 largo sobre un digito 0 seguido de bloques `110` es inofensivo aunque la cadena este llena.**
Usa definiciones y lemas de fractal-geometry-explorer/busy-beaver-explorer (commit 050be45). -/

namespace H122751

open TM

/-- Paridad: si la cadena desborda respondiendo D, antes acepto un numero impar de llamadas. -/
def Impar : Nat → Res → Prop
  | m, .brk .D _ => m % 2 = 1
  | _, _ => True

theorem impar_t0 (m m' : Nat) (o o' : Res) (h : cstep (.t0 false) m o = some (m', o')) : Impar m' o' := by
  rcases o with ⟨a, rows⟩ | rows
  · cases a <;> simp only [cstep, Option.map_eq_some_iff, Option.some.injEq, Prod.mk.injEq] at h
    all_goals first
      | (obtain ⟨rfl, rfl⟩ := h; simp only [Impar, Bool.toNat_false]; omega)
      | (obtain ⟨_, _, rfl, rfl⟩ := h; simp only [Impar, Bool.toNat_false]; omega)
      | simp at h
  · simp only [cstep, Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨_, rfl⟩ := h; trivial

theorem impar_t1 (m m' : Nat) (o o' : Res) (hi : Impar m o) (h : cstep .t1 m o = some (m', o')) : Impar m' o' := by
  rcases o with ⟨a, rows⟩ | rows
  · cases a
    case D =>
      have hi' : m % 2 = 1 := hi
      simp only [cstep] at h
      split at h
      · split at h
        · simp only [Option.some.injEq, Prod.mk.injEq] at h
          obtain ⟨rfl, rfl⟩ := h; simp only [Impar]; omega
        · simp only [Option.some.injEq, Prod.mk.injEq] at h
          obtain ⟨rfl, rfl⟩ := h; simp only [Impar]; omega
        · simp at h
      · split at h <;>
        · simp only [Option.some.injEq, Prod.mk.injEq] at h
          obtain ⟨_, rfl⟩ := h; trivial
    case F =>
      simp only [cstep] at h
      split at h
      · simp only [Option.some.injEq, Prod.mk.injEq] at h
        obtain ⟨_, rfl⟩ := h; trivial
      · split at h <;>
        · simp only [Option.map_eq_some_iff, Prod.mk.injEq] at h
          obtain ⟨_, _, _, rfl⟩ := h; trivial
    case C =>
      simp only [cstep] at h
      split at h
      · simp only [Option.map_eq_some_iff, Prod.mk.injEq] at h
        obtain ⟨_, _, _, rfl⟩ := h; trivial
      · split at h <;>
        · simp only [Option.map_eq_some_iff, Prod.mk.injEq] at h
          obtain ⟨_, _, _, rfl⟩ := h; trivial
    all_goals simp [cstep] at h
  · simp only [cstep, Option.map_eq_some_iff, Prod.mk.injEq] at h
    obtain ⟨_, _, _, rfl⟩ := h; trivial

/-- Digito 0 con `j` bloques `110` del lado de la cabeza. -/
def cero (j : Nat) (rs : List TReg) : List TReg := List.replicate j .t1 ++ .t0 false :: rs

theorem casc_cons (x : TReg) (rs : List TReg) (k m : Nat) (o : Res) (h : casc (x :: rs) k = some (m, o)) :
    ∃ m0 o0, casc rs k = some (m0, o0) ∧ cstep x m0 o0 = some (m, o) := by
  simp only [casc] at h
  split at h
  · simp at h
  · rename_i m0 o0 hc
    split at h
    · simp at h
    · rename_i m' o' hs
      split at h
      · simp only [Option.some.injEq, Prod.mk.injEq] at h
        obtain ⟨rfl, rfl⟩ := h
        exact ⟨m0, o0, hc, hs⟩
      · simp at h

theorem casc_impar (rs : List TReg) (k : Nat) : ∀ (j m : Nat) (o : Res), casc (cero j rs) k = some (m, o) → Impar m o := by
  intro j
  induction j with
  | zero =>
    intro m o h
    obtain ⟨m0, o0, _, hs⟩ := casc_cons _ _ _ _ _ h
    exact impar_t0 _ _ _ _ hs
  | succ j ih =>
    intro m o h
    obtain ⟨m0, o0, hc, hs⟩ := casc_cons .t1 (cero j rs) _ _ _ h
    exact impar_t1 _ _ _ _ (ih m0 o0 hc) hs

/-- La ventana vuelve sin peligro. -/
def Vuelve (L R : Tape) : Prop :=
  ∃ n l' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ =
    some ⟨l', cons true (cons true (cons true R)), s⟩ ∧ Fin l' s

theorem vuelve3 (L L' R : Tape) (h : Pn Q0 3 L L') : Vuelve L R := by
  obtain ⟨n, hn⟩ := r_window L L' R h
  refine ⟨n, _, _, ?_, hn, Or.inr (Or.inr ⟨rfl, rfl, rfl⟩)⟩
  rcases n with _ | n
  · exfalso
    have h1 := congrArg (fun o => (Option.map (fun c : Config => c.r 0) o)) hn
    simp [steps, TM.steps, TM.cons] at h1
  · omega

/-- La unica respuesta mala es desbordar con D en la primera llamada. -/
theorem vuelve_casc (L L1 E R : Tape) (m e : Nat) (o : Res) (he : 2 ≤ e) (hi : Inv o e) (hp : Pn Q0 m L L1)
    (ho : Out o L1 E) (hbad : Impar m o) : Vuelve L R := by
  have h4 : 4 ≤ 2 ^ e := Nat.pow_le_pow_right (by decide : 0 < 2) he
  have h16 : 16 ≤ 2 ^ (e + 2) := Nat.pow_le_pow_right (n := 2) (i := 4) (by decide) (by omega)
  by_cases hm : 3 ≤ m
  · obtain ⟨d, rfl⟩ : ∃ d, m = 3 + d := ⟨m - 3, by omega⟩
    obtain ⟨L2, h3, _⟩ := pn_add 3 d L L1 hp
    exact vuelve3 L L2 R h3
  have hm3 : m = 0 ∨ m = 1 ∨ m = 2 := by omega
  rcases o with ⟨a, rows⟩ | rows
  · cases a
    case D =>
      have hb : m % 2 = 1 := hbad
      obtain rfl : m = 1 := by omega
      exact win_1_D L L1 _ _ R hp ho rfl
    case F =>
      obtain ⟨hok, hcap⟩ := hi
      rcases hm3 with rfl | rfl | rfl
      · exact win_0_F L L1 _ _ R hp ho rfl
      · obtain ⟨r2, h2⟩ := cap_mono rows _ 2 (by omega) hcap
        exact win_1_F L L1 _ _ R hp ho (post_calls rows r2 2 2 E (ok_chain _ 2 rows hok (Or.inr (Or.inl ⟨rfl, rfl⟩))) h2)
      · obtain ⟨r2, h2⟩ := cap_mono rows _ 5 (by omega) hcap
        exact win_2_F L L1 _ _ R hp ho (post_calls rows r2 2 5 E (ok_chain _ 2 rows hok (Or.inr (Or.inl ⟨rfl, rfl⟩))) h2)
    case C =>
      obtain ⟨hok, hcap⟩ := hi
      have hw := ok_chain _ 2 rows hok (Or.inr (Or.inr (Or.inl ⟨rfl, rfl⟩)))
      rcases hm3 with rfl | rfl | rfl
      · obtain ⟨r2, h2⟩ := cap_mono rows _ 1 (by omega) hcap
        exact win_0_C L L1 _ _ R hp ho (post_calls rows r2 2 1 E hw h2)
      · obtain ⟨r2, h2⟩ := cap_mono rows _ 2 (by omega) hcap
        exact win_1_C L L1 _ _ R hp ho (post_calls rows r2 2 2 E hw h2)
      · obtain ⟨r2, h2⟩ := cap_mono rows _ 5 (by omega) hcap
        exact win_2_C L L1 _ _ R hp ho (post_calls rows r2 2 5 E hw h2)
    all_goals exact absurd hi (by simp [Inv])
  · obtain ⟨hok, hcap⟩ := hi
    have hw := ok_chain _ 0 rows hok (Or.inr (Or.inr (Or.inr ⟨rfl, rfl⟩)))
    obtain ⟨r2, h2⟩ := cap_mono rows _ (2 - m) (by omega) hcap
    have h5 : Pn Q0 (2 - m) (pencs rows E) (pencs r2 E) := post_calls rows r2 0 (2 - m) E hw h2
    have h6 := pn_cat m (1 + (2 - m)) L L1 _ hp (pn_cat 1 (2 - m) L1 _ _ ⟨_, ho, rfl⟩ h5)
    rw [show m + (1 + (2 - m)) = 3 by omega] at h6
    exact vuelve3 L _ R h6

/-- La cinta izquierda: ventana, `j` bloques `110`, un digito 0, filas cualesquiera, `k` digitos 1 y el extremo `1 0`. -/
def ceroShape (l : Tape) : Prop :=
  ∃ (j k : Nat) (rs : List TReg) (Z : Tape), OnlyQ0 rs ∧ 4 * (nT rs + j) + 2 ≤ k ∧
    l = wp (tencs (cero j rs) (dones k (wo (wz Z))))

theorem cero_q0 (rs : List TReg) (h : OnlyQ0 rs) : ∀ j, OnlyQ0 (cero j rs) ∧ nT (cero j rs) = nT rs + j := by
  intro j
  induction j with
  | zero => exact ⟨⟨Or.inr ⟨false, rfl⟩, h⟩, rfl⟩
  | succ j ih =>
    refine ⟨⟨Or.inl rfl, ih.1⟩, ?_⟩
    show nT (cero j rs) + 1 = _
    rw [ih.2]; omega

theorem ceroShape_vuelve (l R : Tape) (h : ceroShape l) :
    ∃ n l' s, 0 < n ∧ steps n ⟨l, cons false (cons true (cons true R)), .C⟩ =
      some ⟨l', cons true (cons true (cons true R)), s⟩ ∧ Fin l' s := by
  obtain ⟨j, k, rs, Z, hq, hk, rfl⟩ := h
  obtain ⟨hq', hn⟩ := cero_q0 rs hq j
  obtain ⟨m, o, hc, hi⟩ := casc_room k (cero j rs) hq' (by omega)
  obtain ⟨L1, h1, h2⟩ := ovf Z k _ m o hc
  exact vuelve_casc _ L1 _ R m (k - 4 * nT (cero j rs)) o (by omega) hi h1 h2 (casc_impar rs k j m o hc)

theorem good_fin (l R : Tape) (s : St) (hR : R 0 = false) (hRk : ∀ k, ¬ W3 R (k + 1)) (hf : Fin l s) :
    Good ⟨l, cons true (cons true (cons true R)), s⟩ := by
  have hr : ∀ s', (s' = St.A ∨ s' = St.D) → Good ⟨l, cons true (cons true (cons true R)), s'⟩ := by
    intro s' hs'
    have g := (good_end (cons true (cons false l)) R hR hRk ⟨rfl, rfl⟩).right
    refine ⟨g, ?_, ?_, ?_, ?_, ?_⟩ <;> rcases hs' with rfl | rfl <;> simp
  rcases hf with h | h | ⟨rfl, h0, h1⟩
  · exact hr s (Or.inl h)
  · exact hr s (Or.inr h)
  · exact good_end l R hR hRk ⟨h0, h1⟩

theorem long_p2_cero (c : Config) (hg : Good c) (hp : LongP2 c) (hs : ceroShape c.l) :
    ∃ k c', 0 < k ∧ steps k c = some c' ∧ Good c' := by
  obtain ⟨l, r, s⟩ := c
  obtain ⟨⟨hst, h0, h1, h2⟩, _, _, _⟩ := hp
  simp only at hst h0 h1 h2 hs; subst hst
  obtain ⟨R, hRdef⟩ : ∃ R, R = tail (tail (tail r)) := ⟨_, rfl⟩
  have hr : r = cons false (cons true (cons true R)) := by
    have := tape_eq3 r; rw [h0, h1, h2] at this; rw [hRdef]; exact this
  have hR0 : R 0 = false := by
    have := hg.right 0
    simp only [W3] at this
    have h3 : r 3 = false := by
      cases h : r 3
      · rfl
      · exact (this ⟨h1, h2, h⟩).elim
    rw [hRdef]; exact h3
  have hRk : ∀ k, ¬ W3 R (k + 1) := by
    intro k hw
    apply hg.right (k + 3)
    rw [hRdef] at hw
    exact hw
  rw [hr]
  obtain ⟨n, l', s', hn, hrun, hf⟩ := ceroShape_vuelve l R hs
  exact ⟨n, _, hn, hrun, good_fin l' R s' hR0 hRk hf⟩

/-- **Reduccion mejorada.** Si la maquina se detiene desde la cinta en blanco, pasa por un P2 largo cuya cinta
izquierda no es una cadena que absorba el +3, *ni* una cadena (llena o no) con un digito 0 antes de sus bloques. -/
theorem halts_needs_p2_sin_cero (h : HaltsFromBlank) :
    ∃ n c, steps n init = some c ∧ LongP2 c ∧ ¬ chainShape c.l ∧ ¬ ceroShape c.l := by
  obtain ⟨n, c', hc', hstop⟩ := h
  have hnone : steps (n + 1) init = none := by
    have := steps_add_eq 1 n init c' hc'
    rw [show 1 + n = n + 1 by omega] at this
    rw [this]; simp [steps, TM.steps, hstop]
  refine Classical.byContradiction fun hno => ?_
  exact good_run_S (fun d => chainShape d.l ∨ ceroShape d.l)
    (fun d hg hp hs => hs.elim (long_p2_chain d hg hp) (long_p2_cero d hg hp)) (n + 1) init good_init
    (fun m _ d hd hl => Classical.byContradiction fun hs =>
      hno ⟨m, d, hd, hl, fun a => hs (Or.inl a), fun a => hs (Or.inr a)⟩) hnone

end H122751

#print axioms H122751.ceroShape_vuelve
#print axioms H122751.halts_needs_p2_sin_cero
