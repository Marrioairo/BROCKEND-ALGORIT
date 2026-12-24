import MarFina
import MarParidad

/-!
# El P2 largo con holgura fina (MAR, TecNM, con Claude)

Un P2 largo sobre una cadena de filas Q0 fina solo puede ser peligroso si la cadena está llena del todo y desborda
con D en la primera llamada (`casc = (0, D)`). Y con un dígito 0 debajo de los bloques eso no ocurre. Mejora
`ceroShape_vuelve`: la condición `k ≥ 4t + 2` pasa a ser la holgura fina.
-/

namespace H122751
open TM

theorem inv_de_invF (o : Res) (h : Nat) (h3 : 3 ≤ h) (hi : InvF o h) : Inv o 2 := by
  match o, hi with
  | .brk .D _, ⟨a, c, s⟩ => exact ⟨a, cap_by _ _ _ c (by simp; omega), s⟩
  | .brk .F _, ⟨a, c⟩ => exact ⟨a, cap_by _ _ _ c (by simp; omega)⟩
  | .brk .C _, ⟨a, c⟩ => exact ⟨a, cap_by _ _ _ c (by simp; omega)⟩
  | .abs _, ⟨a, c⟩ => exact ⟨a, cap_by _ _ _ c (by simp; omega)⟩

/-- La cinta izquierda de un P2 largo inofensivo: una cadena fina que no desborda con D en la primera llamada. -/
def finaShape (l : Tape) : Prop :=
  ∃ (k : Nat) (rs : List TReg) (Z : Tape), OnlyQ0 rs ∧ fina k rs ∧ 3 ≤ hol k rs ∧
    (∀ rows, casc rs k ≠ some (0, .brk .D rows)) ∧ l = wp (tencs rs (dones k (wo (wz Z))))

theorem finaShape_vuelve (l R : Tape) (h : finaShape l) :
    ∃ n l' s, 0 < n ∧ steps n ⟨l, cons false (cons true (cons true R)), .C⟩ =
      some ⟨l', cons true (cons true (cons true R)), s⟩ ∧ Fin l' s := by
  obtain ⟨k, rs, Z, hq, hf, h3, hno, rfl⟩ := h
  obtain ⟨m, o, L1, hc, h1, h2, hi⟩ := ovf_fina Z k rs hq hf
  by_cases hb : Impar m o
  · exact vuelve_casc _ L1 _ R m 2 o (by omega) (inv_de_invF o _ h3 hi) h1 h2 hb
  · rcases o with ⟨a, rows⟩ | rows
    · cases a
      case D =>
        have hm : m % 2 = 0 := by simp only [Impar] at hb; omega
        have h0 : m ≠ 0 := fun e => hno rows (by rw [hc, e])
        by_cases hm3 : 3 ≤ m
        · obtain ⟨d, rfl⟩ : ∃ d, m = 3 + d := ⟨m - 3, by omega⟩
          obtain ⟨L2, h3', _⟩ := pn_add 3 d _ L1 h1
          exact vuelve3 _ L2 R h3'
        · obtain rfl : m = 2 := by omega
          exact win_2_D _ L1 _ _ R h1 h2 rfl
      all_goals exact absurd trivial hb
    · exact absurd trivial hb

/-- Un dígito 0 debajo de los bloques basta, si la cadena es fina. -/
theorem finaShape_cero (j k : Nat) (rs : List TReg) (Z : Tape) (hq : OnlyQ0 rs) (hf : fina k (cero j rs))
    (h3 : 3 ≤ hol k (cero j rs)) : finaShape (wp (tencs (cero j rs) (dones k (wo (wz Z))))) :=
  ⟨k, _, Z, (cero_q0 rs hq j).1, hf, h3, fun rows h => by
    have := casc_impar rs k j 0 _ h; simp [Impar] at this, rfl⟩

theorem long_p2_fina (c : Config) (hg : Good c) (hp : LongP2 c) (hs : finaShape c.l) :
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
  obtain ⟨n, l', s', hn, hrun, hf⟩ := finaShape_vuelve l R hs
  exact ⟨n, _, hn, hrun, good_fin l' R s' hR0 hRk hf⟩

/-- **Reducción.** Si la máquina se detiene, pasa por un P2 largo cuya cinta izquierda no es una cadena que absorba el
+3, ni una cadena fina que resista la primera llamada. -/
theorem halts_needs_p2_no_fina (h : HaltsFromBlank) :
    ∃ n c, steps n init = some c ∧ LongP2 c ∧ ¬ chainShape c.l ∧ ¬ finaShape c.l := by
  obtain ⟨n, c', hc', hstop⟩ := h
  have hnone : steps (n + 1) init = none := by
    have := steps_add_eq 1 n init c' hc'
    rw [show 1 + n = n + 1 by omega] at this
    rw [this]; simp [steps, TM.steps, hstop]
  refine Classical.byContradiction fun hno => ?_
  exact good_run_S (fun d => chainShape d.l ∨ finaShape d.l)
    (fun d hg hp hs => hs.elim (long_p2_chain d hg hp) (long_p2_fina d hg hp)) (n + 1) init good_init
    (fun m _ d hd hl => Classical.byContradiction fun hs =>
      hno ⟨m, d, hd, hl, fun a => hs (Or.inl a), fun a => hs (Or.inr a)⟩) hnone

end H122751
