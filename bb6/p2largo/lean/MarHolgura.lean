import Room

/-!
# Holgura por densidad (MAR, TecNM, con Claude)

`Room.lean` (del otro equipo) da resultado de `casc` cuando la racha superior cumple `k ≥ 4·(bloques) + 2`. Su paso para
un dígito conserva el exponente de la holgura aunque el dígito la duplica. Aquí se cobra esa ganancia: cada dígito
suma 1, salvo el que va justo delante de un bloque, y cada bloque resta 4. La condición `denso` se pide en cada bloque,
contando solo lo que hay detrás de él, así que no depende de que la racha superior sea larga frente a todos los
bloques. `denso_de_largo` muestra que la condición de ellos la implica.
-/

namespace H122751
open TM

/-- La fila más cercana al motor es un bloque `110`. -/
def frenteT : List TReg → Bool
  | .t1 :: _ => true
  | _ => false

/-- Exponente de la holgura de la cadena re-tipada: `2^ex − 1` llamadas. -/
def ex (k : Nat) : List TReg → Nat
  | [] => k
  | .t1 :: rs => ex k rs - 4
  | _ :: rs => if frenteT rs then ex k rs else ex k rs + 1

/-- Cada bloque tiene detrás holgura para pagarse. -/
def denso (k : Nat) : List TReg → Prop
  | [] => 2 ≤ k
  | .t1 :: rs => denso k rs ∧ 6 ≤ ex k rs
  | _ :: rs => denso k rs

/-- La ruptura contesta D, o se absorbió. -/
def esAD : Res → Prop
  | .brk .D _ => True
  | .abs _ => True
  | _ => False

/-- Detrás de una respuesta D o absorbida, un dígito duplica la holgura. -/
theorem step_t0_gana (b : Bool) (m0 : Nat) (o0 : Res) (e : Nat) (hi : Inv o0 e) (ha : esAD o0) :
    ∃ m o, cstep (.t0 b) m0 o0 = some (m, o) ∧ Inv o (e + 1) ∧ esAD o := by
  have h2 : 2 ^ (e + 1) = 2 ^ e * 2 := by rw [Nat.pow_succ]
  have hp : 1 ≤ 2 ^ e := Nat.one_le_two_pow
  match o0, hi, ha with
  | .abs rows, ⟨hok, hc⟩, _ =>
    rw [okA] at hok
    refine ⟨_, _, rfl, ⟨(okA _).2 ⟨fit_cons _ _ 0 hok.1 hok.2 rfl, rfl⟩, ?_⟩, trivial⟩
    rw [cap_cons]; exact cap_by _ _ _ hc (by simp only [PR.carry, TReg.carry, Bool.toNat_false]; omega)
  | .brk .D rows, ⟨hok, hc, _⟩, _ =>
    rw [okD] at hok
    refine ⟨_, _, rfl, ⟨(okD _).2 ⟨fit_cons _ _ 3 hok.1 hok.2 rfl, rfl⟩, ?_, Or.inl ⟨false, rows, rfl⟩⟩, trivial⟩
    rw [cap_cons]; exact cap_by _ _ _ hc (by simp only [t6f, PR.carry, TReg.carry, Bool.toNat_false]; omega)

/-- Un dígito siempre deja una respuesta D o absorbida. -/
theorem cstep_t0_AD (b : Bool) (m0 m : Nat) (o0 o : Res) (h : cstep (.t0 b) m0 o0 = some (m, o)) : esAD o := by
  cases o0 with
  | abs rows => simp only [cstep, Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨_, rfl⟩ := h; trivial
  | brk a rows =>
    cases a <;> simp only [cstep, Option.map_eq_some_iff, Option.some.injEq, Prod.mk.injEq, reduceCtorEq] at h
    · obtain ⟨_, _, _, rfl⟩ := h; trivial
    · obtain ⟨_, rfl⟩ := h; trivial
    · obtain ⟨_, _, _, rfl⟩ := h; trivial

/-- **Una cadena densa siempre tiene holgura**: `casc` da resultado y la cadena re-tipada admite `2^ex − 1` llamadas. -/
theorem casc_densa (k : Nat) : ∀ rs : List TReg, OnlyQ0 rs → denso k rs →
    2 ≤ ex k rs ∧ ∃ m o, casc rs k = some (m, o) ∧ Inv o (ex k rs) ∧ (frenteT rs = false → esAD o) := by
  intro rs
  induction rs with
  | nil =>
    intro _ hk
    have hk' : 2 ≤ k := hk
    obtain ⟨m, o, hc, hi⟩ := casc_room k [] trivial (by simpa [nT] using hk')
    refine ⟨hk', m, o, hc, by simpa [nT, ex] using hi, fun _ => ?_⟩
    simp only [casc] at hc
    split at hc
    · simp only [Option.some.injEq, Prod.mk.injEq] at hc; obtain ⟨_, rfl⟩ := hc; trivial
    · simp at hc
  | cons x rs ih =>
    intro hq hd
    obtain ⟨hx, hq'⟩ := hq
    rcases hx with rfl | ⟨b, rfl⟩
    · obtain ⟨hd', h6⟩ := hd
      obtain ⟨_, m0, o0, hc, hi, _⟩ := ih hq' hd'
      have he : ex k rs = (ex k rs - 4) + 4 := by omega
      rw [he] at hi
      obtain ⟨m, o, hs, hi'⟩ := step_t1_room m0 o0 _ (by omega) hi
      refine ⟨by simp only [ex]; omega, m, o, ?_, by simpa only [ex] using hi', fun h => by simp [frenteT] at h⟩
      simp [casc, hc, hs, okOut_of_inv o _ hi']
    · have hd' : denso k rs := hd
      obtain ⟨h2, m0, o0, hc, hi, ha⟩ := ih hq' hd'
      cases hf : frenteT rs with
      | true =>
        obtain ⟨m, o, hs, hi'⟩ := step_t0_room b m0 o0 _ h2 hi
        refine ⟨by simpa [ex, hf] using h2, m, o, ?_, by simpa [ex, hf] using hi', fun _ => cstep_t0_AD b m0 m o0 o hs⟩
        simp [casc, hc, hs, okOut_of_inv o _ hi']
      | false =>
        obtain ⟨m, o, hs, hi', ha'⟩ := step_t0_gana b m0 o0 _ hi (ha hf)
        refine ⟨by simp [ex, hf]; omega, m, o, ?_, by simpa [ex, hf] using hi', fun _ => ha'⟩
        simp [casc, hc, hs, okOut_of_inv o _ hi']

/-- **El desbordamiento de una cadena densa entera**, sin pedir que la racha superior sea larga. -/
theorem ovf_densa (Z : Tape) (k : Nat) (rs : List TReg) (hq : OnlyQ0 rs) (hk : denso k rs) :
    ∃ m o L1, casc rs k = some (m, o) ∧ Pn Q0 m (tencs rs (dones k (wo (wz Z)))) L1 ∧ Out o L1 (wd0t Z) ∧
      Inv o (ex k rs) := by
  obtain ⟨_, m, o, hc, hi, _⟩ := casc_densa k rs hq hk
  obtain ⟨L1, h1, h2⟩ := ovf Z k rs m o hc
  exact ⟨m, o, L1, hc, h1, h2, hi⟩

theorem ex_largo (k : Nat) : ∀ rs : List TReg, OnlyQ0 rs → k ≤ ex k rs + 4 * nT rs := by
  intro rs
  induction rs with
  | nil => intro _; simp [ex, nT]
  | cons x rs ih =>
    intro ⟨hx, hq⟩
    have := ih hq
    rcases hx with rfl | ⟨b, rfl⟩
    · simp only [ex, nT]; omega
    · simp only [ex, nT]; split <;> omega

/-- La condición `k ≥ 4·(bloques) + 2` del otro equipo implica la densidad. -/
theorem denso_de_largo (k : Nat) : ∀ rs : List TReg, OnlyQ0 rs → 4 * nT rs + 2 ≤ k → denso k rs := by
  intro rs
  induction rs with
  | nil => intro _ h; simpa [denso, nT] using h
  | cons x rs ih =>
    intro ⟨hx, hq⟩ h
    have hl := ex_largo k rs hq
    rcases hx with rfl | ⟨b, rfl⟩
    · simp only [nT] at h; exact ⟨ih hq (by omega), by omega⟩
    · simp only [nT] at h; exact ih hq h

end H122751
