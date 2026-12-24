import MarHolgura

/-!
# Holgura fina (MAR, TecNM, con Claude)

La holgura contada en llamadas: un dígito hace `h → 2h + 1` y un bloque `h → (h − 2)/3`, que es el coste real de un
multiplicador (log2 3 bits, no 4). Solo se pide `h ≥ 2` antes de cada bloque. Lo que lo permite es que tras una ruptura
F o C la cadena re-tipada guarda `6h + 5` llamadas: el dígito siguiente se vuelve multiplicador y las gasta.
-/

namespace H122751
open TM

/-- Llamadas que admite, al menos, la cadena re-tipada. -/
def hol (k : Nat) : List TReg → Nat
  | [] => 2 ^ k - 1
  | .t1 :: rs => (hol k rs - 2) / 3
  | _ :: rs => 2 * hol k rs + 1

/-- Antes de cada bloque quedan al menos dos llamadas. -/
def fina (k : Nat) : List TReg → Prop
  | [] => 1 ≤ k
  | .t1 :: rs => fina k rs ∧ 2 ≤ hol k rs
  | _ :: rs => fina k rs

def InvF : Res → Nat → Prop
  | .brk .D rows, h => okOut (.brk .D rows) = true ∧ capOK rows h ∧
      ((∃ b rest, rows = .r (.t6 b) :: rest) ∨ (∃ rest, rows = .r .t7 :: rest))
  | .brk .F rows, h => okOut (.brk .F rows) = true ∧ capOK rows (6 * h + 5)
  | .brk .C rows, h => okOut (.brk .C rows) = true ∧ capOK rows (6 * h + 5)
  | .abs rows, h => okOut (.abs rows) = true ∧ capOK rows h
  | _, _ => False

theorem okOut_invF (o : Res) (h : Nat) (hi : InvF o h) : okOut o = true := by
  match o, hi with
  | .brk .D _, hi => exact hi.1
  | .brk .F _, hi => exact hi.1
  | .brk .C _, hi => exact hi.1
  | .abs _, hi => exact hi.1

local macro "cuentas" : tactic =>
  `(tactic| (simp only [t6f, PR.carry, TReg.carry, Bool.toNat_false, Bool.toNat_true]; omega))

/-- Un dígito: `h → 2h + 1`. -/
theorem fina_t0 (b : Bool) (m0 : Nat) (o0 : Res) (h : Nat) (hi : InvF o0 h) :
    ∃ m o, cstep (.t0 b) m0 o0 = some (m, o) ∧ InvF o (2 * h + 1) := by
  match o0, hi with
  | .abs rows, ⟨hok, hc⟩ =>
    rw [okA] at hok
    refine ⟨_, _, rfl, (okA _).2 ⟨fit_cons _ _ 0 hok.1 hok.2 rfl, rfl⟩, ?_⟩
    rw [cap_cons]; exact cap_by _ _ _ hc (by cuentas)
  | .brk .D rows, ⟨hok, hc, _⟩ =>
    rw [okD] at hok
    refine ⟨_, _, rfl, (okD _).2 ⟨fit_cons _ _ 3 hok.1 hok.2 rfl, rfl⟩, ?_, Or.inl ⟨false, rows, rfl⟩⟩
    rw [cap_cons]; exact cap_by _ _ _ hc (by cuentas)
  | .brk .F rows, ⟨hok, hc⟩ =>
    rw [okF] at hok
    obtain ⟨r2, hr2⟩ := pab_of_cap rows _ 2 hc (by omega)
    obtain ⟨f1, f2⟩ := pabsorb_fit rows r2 2 2 hr2
    refine ⟨2 * m0 + 1 - b.toNat, .brk .D (.r .t7 :: r2), by simp [cstep, hr2],
      (okD _).2 ⟨fit_cons _ _ 2 (f1.trans hok.1) (f2.trans hok.2) rfl, rfl⟩, ?_, Or.inr ⟨r2, rfl⟩⟩
    rw [cap_cons]; exact cap_after rows 2 _ r2 hr2 (cap_by _ _ _ hc (by cuentas))
  | .brk .C rows, ⟨hok, hc⟩ =>
    rw [okC] at hok
    obtain ⟨r2, hr2⟩ := pab_of_cap rows _ 2 hc (by omega)
    obtain ⟨f1, f2⟩ := pabsorb_fit rows r2 2 2 hr2
    refine ⟨2 * m0 + 1 - b.toNat, .brk .D (.r .t7 :: r2), by simp [cstep, hr2],
      (okD _).2 ⟨fit_cons _ _ 2 (f1.trans hok.1) (f2.trans hok.2) rfl, rfl⟩, ?_, Or.inr ⟨r2, rfl⟩⟩
    rw [cap_cons]; exact cap_after rows 2 _ r2 hr2 (cap_by _ _ _ hc (by cuentas))

theorem pwfb_cambia (r r' : PR) (rest : List PR) (hn : r.nx = r'.nx) (h : pwfb (r :: rest) = true) :
    pwfb (r' :: rest) = true := by
  cases rest with
  | nil => rfl
  | cons r3 rest => simp only [pwfb, Bool.and_eq_true, beq_iff_eq] at h ⊢; exact ⟨h.1.trans hn, h.2⟩

/-- Un bloque: `h → (h − 2)/3`, si `h ≥ 2`. -/
theorem fina_t1 (m0 : Nat) (o0 : Res) (h : Nat) (h2 : 2 ≤ h) (hi : InvF o0 h) :
    ∃ m o, cstep .t1 m0 o0 = some (m, o) ∧ InvF o ((h - 2) / 3) := by
  match o0, hi with
  | .abs rows, ⟨hok, hc⟩ =>
    rw [okA] at hok
    obtain ⟨r2, hr2⟩ := pab_of_cap rows _ (2 - m0 % 3) hc (by omega)
    obtain ⟨f1, f2⟩ := pabsorb_fit rows r2 _ 0 hr2
    refine ⟨m0 / 3, .abs (.r .t1 :: r2), by simp [cstep, hr2],
      (okA _).2 ⟨fit_cons _ _ 0 (f1.trans hok.1) (f2.trans hok.2) rfl, rfl⟩, ?_⟩
    rw [cap_cons]; exact cap_after rows _ _ r2 hr2 (cap_by _ _ _ hc (by cuentas))
  | .brk .D rows, ⟨hok, hc, hs⟩ =>
    rw [okD] at hok
    rcases (by omega : m0 % 3 = 0 ∨ m0 % 3 = 1 ∨ m0 % 3 = 2) with hj | hj | hj
    · rcases hs with ⟨b, rest, rfl⟩ | ⟨rest, rfl⟩
      · refine ⟨m0 / 3, .brk .D (.r .t7 :: .r (.t16 b) :: rest), by simp [cstep, hj],
          (okD _).2 ⟨fit_cons _ _ 2 (pwfb_cambia (.r (.t6 b)) _ _ rfl hok.1) rfl rfl, rfl⟩, ?_, Or.inr ⟨_, rfl⟩⟩
        rw [cap_cons] at hc; rw [cap_cons, cap_cons]
        exact cap_by _ _ _ hc (by cases b <;> cuentas)
      · refine ⟨m0 / 3, .brk .D (.r .t7 :: .r .t18 :: rest), by simp [cstep, hj],
          (okD _).2 ⟨fit_cons _ _ 2 (pwfb_cambia (.r .t7) _ _ rfl hok.1) rfl rfl, rfl⟩, ?_, Or.inr ⟨_, rfl⟩⟩
        rw [cap_cons] at hc; rw [cap_cons, cap_cons]
        exact cap_by _ _ _ hc (by cuentas)
    · refine ⟨m0 / 3, .brk .F (.r (.t16 false) :: rows), by simp [cstep, hj],
        (okF _).2 ⟨fit_cons _ _ 3 hok.1 hok.2 rfl, rfl⟩, ?_⟩
      rw [cap_cons]; exact cap_by _ _ _ hc (by cuentas)
    · refine ⟨m0 / 3, .brk .C (.r (.t16 false) :: rows), by simp [cstep, hj],
        (okC _).2 ⟨fit_cons _ _ 3 hok.1 hok.2 rfl, rfl⟩, ?_⟩
      rw [cap_cons]; exact cap_by _ _ _ hc (by cuentas)
  | .brk .F rows, ⟨hok, hc⟩ =>
    rw [okF] at hok
    obtain ⟨r2, hr2⟩ := pab_of_cap rows _ 2 hc (by omega)
    obtain ⟨f1, f2⟩ := pabsorb_fit rows r2 2 2 hr2
    rcases (by omega : m0 % 3 = 0 ∨ m0 % 3 = 1 ∨ m0 % 3 = 2) with hj | hj | hj
    · refine ⟨m0 / 3, .abs (.j :: rows), by simp [cstep, hj],
        (okA _).2 ⟨fit_cons _ _ 2 hok.1 hok.2 rfl, rfl⟩, ?_⟩
      rw [cap_cons]
      refine cap_by _ _ _ hc ?_
      cases hn : (h - 2) / 3 with
      | zero => simp only [PR.carry]; omega
      | succ n => simp only [PR.carry, Bool.toNat_false]; omega
    · refine ⟨m0 / 3, .abs (.r (.t4 false) :: r2), by simp [cstep, hj, hr2],
        (okA _).2 ⟨fit_cons _ _ 2 (f1.trans hok.1) (f2.trans hok.2) rfl, rfl⟩, ?_⟩
      rw [cap_cons]; exact cap_after rows 2 _ r2 hr2 (cap_by _ _ _ hc (by cuentas))
    · refine ⟨m0 / 3, .brk .C (.r .t18 :: r2), by simp [cstep, hj, hr2],
        (okC _).2 ⟨fit_cons _ _ 2 (f1.trans hok.1) (f2.trans hok.2) rfl, rfl⟩, ?_⟩
      rw [cap_cons]; exact cap_after rows 2 _ r2 hr2 (cap_by _ _ _ hc (by cuentas))
  | .brk .C rows, ⟨hok, hc⟩ =>
    rw [okC] at hok
    obtain ⟨r2, hr2⟩ := pab_of_cap rows _ 2 hc (by omega)
    obtain ⟨f1, f2⟩ := pabsorb_fit rows r2 2 2 hr2
    rcases (by omega : m0 % 3 = 0 ∨ m0 % 3 = 1 ∨ m0 % 3 = 2) with hj | hj | hj
    · obtain ⟨r1, hr1⟩ := pab_of_cap rows _ 1 hc (by omega)
      obtain ⟨g1, g2⟩ := pabsorb_fit rows r1 1 2 hr1
      refine ⟨m0 / 3, .abs (.r (.t4 false) :: r1), by simp [cstep, hj, hr1],
        (okA _).2 ⟨fit_cons _ _ 2 (g1.trans hok.1) (g2.trans hok.2) rfl, rfl⟩, ?_⟩
      rw [cap_cons]; exact cap_after rows 1 _ r1 hr1 (cap_by _ _ _ hc (by cuentas))
    · refine ⟨m0 / 3, .abs (.r (.t4 false) :: r2), by simp [cstep, hj, hr2],
        (okA _).2 ⟨fit_cons _ _ 2 (f1.trans hok.1) (f2.trans hok.2) rfl, rfl⟩, ?_⟩
      rw [cap_cons]; exact cap_after rows 2 _ r2 hr2 (cap_by _ _ _ hc (by cuentas))
    · refine ⟨m0 / 3, .brk .C (.r .t18 :: r2), by simp [cstep, hj, hr2],
        (okC _).2 ⟨fit_cons _ _ 2 (f1.trans hok.1) (f2.trans hok.2) rfl, rfl⟩, ?_⟩
      rw [cap_cons]; exact cap_after rows 2 _ r2 hr2 (cap_by _ _ _ hc (by cuentas))

/-- **Una cadena fina siempre tiene resultado**, con la holgura `hol`. -/
theorem casc_fina (k : Nat) : ∀ rs : List TReg, OnlyQ0 rs → fina k rs →
    ∃ m o, casc rs k = some (m, o) ∧ InvF o (hol k rs) := by
  intro rs
  induction rs with
  | nil =>
    intro _ hk
    obtain ⟨k', rfl⟩ : ∃ k', k = k' + 1 := ⟨k - 1, by have : 1 ≤ k := hk; omega⟩
    have hok : okOut (.brk .D (List.replicate (k' + 1) t6f)) = true := by
      rw [okD]; exact ⟨pwfb_zeros (k' + 1), rfl⟩
    refine ⟨0, .brk .D (List.replicate (k' + 1) t6f), by simp [casc, hok], hok, ?_, Or.inl ⟨false, List.replicate k' t6f, rfl⟩⟩
    exact cap_zeros _ _ (by have := Nat.one_le_two_pow (n := k' + 1); simp only [hol]; omega)
  | cons x rs ih =>
    intro ⟨hx, hq⟩ hf
    rcases hx with rfl | ⟨b, rfl⟩
    · obtain ⟨m0, o0, hc, hi⟩ := ih hq hf.1
      obtain ⟨m, o, hs, hi'⟩ := fina_t1 m0 o0 _ hf.2 hi
      exact ⟨m, o, by simp [casc, hc, hs, okOut_invF o _ hi'], hi'⟩
    · obtain ⟨m0, o0, hc, hi⟩ := ih hq hf
      obtain ⟨m, o, hs, hi'⟩ := fina_t0 b m0 o0 _ hi
      exact ⟨m, o, by simp [casc, hc, hs, okOut_invF o _ hi'], hi'⟩

/-- **El desbordamiento de una cadena fina entera.** -/
theorem ovf_fina (Z : Tape) (k : Nat) (rs : List TReg) (hq : OnlyQ0 rs) (hk : fina k rs) :
    ∃ m o L1, casc rs k = some (m, o) ∧ Pn Q0 m (tencs rs (dones k (wo (wz Z)))) L1 ∧ Out o L1 (wd0t Z) ∧
      InvF o (hol k rs) := by
  obtain ⟨m, o, hc, hi⟩ := casc_fina k rs hq hk
  obtain ⟨L1, h1, h2⟩ := ovf Z k rs m o hc
  exact ⟨m, o, L1, hc, h1, h2, hi⟩

end H122751
