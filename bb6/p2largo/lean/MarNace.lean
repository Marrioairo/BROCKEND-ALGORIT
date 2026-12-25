import MarNaceReglas

/-! Proyecto de MAR (TecNM), con Claude.
**La paridad es par cuando nace el desfase.** Si el contador derecho esta alineado cuando la cadena desborda, el
transitorio acaba con el motor en marcha y, si queda una celda desfasada, la paridad P de MarSuma.lean es par.
Usa definiciones y lemas de fractal-geometry-explorer/busy-beaver-explorer (commit 050be45). -/

namespace H122751

open TM

/-! ## La celda desfasada -/

def RsOk (rs : List RReg) : Prop := ∀ r ∈ rs, r.ok

/-- Paridad de `b` mas los digitos; un bloque x2 la reinicia, porque solo cuentan los digitos posteriores al ultimo. -/
def ParPar : Nat → List RReg → Prop
  | b, [] => b % 2 = 0
  | b, .t d :: rs => ParPar (b + d) rs
  | _, .x :: rs => ParPar 0 rs

theorem parpar_mod : ∀ (rs : List RReg) (a b : Nat), a % 2 = b % 2 → ParPar a rs → ParPar b rs
  | [], a, b, h, p => by simp only [ParPar] at *; omega
  | .t d :: rs, a, b, h, p => parpar_mod rs (a + d) (b + d) (by omega) p
  | .x :: _, _, _, _, p => p

/-- Los tres desfases que puede dejar el transitorio, delante de cualquier cinta. -/
inductive Desf : Tape → Prop
  | s0110 (R : Tape) : Desf (cons false (wt1 R))
  | s0010 (R : Tape) : Desf (cons false (wt0 R))
  | s1011 (R : Tape) : Desf (cons true (cons false (wt1 R)))

/-- Lo que hay a la derecha del motor, con bit bajo `b` a la izquierda: un contador alineado (quiza sin su `1` final), un
desfase precedido de regiones con paridad par, o `1 1 1 0` pegado al motor con paridad impar. -/
def Sano (b : Nat) (R : Tape) : Prop :=
  (∃ pre, RsOk pre ∧ (R = rencs pre rend ∨ R = rencs pre blank)) ∨
  (∃ pre S, RsOk pre ∧ ParPar b pre ∧ Desf S ∧ R = rencs pre S) ∨
  (∃ d R', d < 3 ∧ (b + d) % 2 = 1 ∧ R = digw d (cons true (wt1 R')))

theorem sano_mod (a b : Nat) (R : Tape) (h : a % 2 = b % 2) (s : Sano a R) : Sano b R := by
  rcases s with s | ⟨pre, S, h1, h2, h3, h4⟩ | ⟨d, R', h1, h2, h3⟩
  · exact Or.inl s
  · exact Or.inr (Or.inl ⟨pre, S, h1, parpar_mod pre a b h h2, h3, h4⟩)
  · exact Or.inr (Or.inr ⟨d, R', h1, by omega, h3⟩)

/-- Como `Sano` sin el tercer caso; se puede anteponer una region. -/
def Sano2 (b : Nat) (R : Tape) : Prop :=
  (∃ pre, RsOk pre ∧ (R = rencs pre rend ∨ R = rencs pre blank)) ∨
  (∃ pre S, RsOk pre ∧ ParPar b pre ∧ Desf S ∧ R = rencs pre S)

theorem Sano2.sano {b : Nat} {R : Tape} (h : Sano2 b R) : Sano b R := h.elim Or.inl (fun x => Or.inr (Or.inl x))

theorem ok_cons {r : RReg} {rs : List RReg} (h : r.ok) (hs : RsOk rs) : RsOk (r :: rs) := by
  intro q hq
  rcases List.mem_cons.mp hq with e | e
  · rw [e]; exact h
  · exact hs q e

theorem sano2_t (d b : Nat) (R : Tape) (hd : d < 3) (h : Sano2 (b + d) R) : Sano2 b (digw d R) := by
  rcases h with ⟨pre, h1, h2⟩ | ⟨pre, S, h1, h2, h3, h4⟩
  · refine Or.inl ⟨.t d :: pre, ok_cons hd h1, ?_⟩
    rcases h2 with e | e <;> subst e
    · exact Or.inl rfl
    · exact Or.inr rfl
  · subst h4; exact Or.inr ⟨.t d :: pre, S, ok_cons hd h1, h2, h3, rfl⟩

theorem sano2_x (b : Nat) (R : Tape) (h : Sano2 0 R) : Sano2 b (wx R) := by
  rcases h with ⟨pre, h1, h2⟩ | ⟨pre, S, h1, h2, h3, h4⟩
  · refine Or.inl ⟨.x :: pre, ok_cons trivial h1, ?_⟩
    rcases h2 with e | e <;> subst e
    · exact Or.inl rfl
    · exact Or.inr rfl
  · subst h4; exact Or.inr ⟨.x :: pre, S, ok_cons trivial h1, h2, h3, rfl⟩

theorem ok_tail {r : RReg} {rs : List RReg} (h : RsOk (r :: rs)) : r.ok ∧ RsOk rs :=
  ⟨h r (by simp), fun q hq => h q (by simp [hq])⟩

theorem sano2_blank (b : Nat) : Sano2 b blank := Or.inl ⟨[], fun _ h => by simp at h, Or.inr rfl⟩

/-- Restos `0` y `1 0` delante de un contador alineado, con paridad par. -/
theorem restos : ∀ (rs : List RReg), RsOk rs → ∀ b : Nat, b % 2 = 0 →
    Sano2 b (cons false (rencs rs rend)) ∧ Sano2 b (cons true (cons false (rencs rs rend)))
  | [], _, b, hb => by
    constructor
    · have e : cons false (rencs [] rend) = digw 0 blank := by
        simp only [rencs, rend, digw, wt0, cons_false_blank]
      rw [e]; exact sano2_t 0 b _ (by omega) (sano2_blank _)
    · have e : cons true (cons false (rencs [] rend)) = wx blank := by
        simp only [rencs, rend, wx, cons_false_blank]
      rw [e]; exact sano2_x b _ (sano2_blank _)
  | r :: rs, h, b, hb => by
    obtain ⟨hr, hs⟩ := ok_tail h
    have hn : RsOk [] := fun _ h => by simp at h
    cases r with
    | x =>
      obtain ⟨_, i2⟩ := restos rs hs 0 rfl
      obtain ⟨_, i2'⟩ := restos rs hs b hb
      exact ⟨sano2_t 0 b _ (by omega) i2', sano2_x b _ i2⟩
    | t d =>
      have hd : d < 3 := hr
      rcases (show d = 0 ∨ d = 1 ∨ d = 2 by omega) with e | e | e <;> subst e
      · exact ⟨Or.inr ⟨[], _, hn, hb, .s0010 _, rfl⟩,
          sano2_t 2 b _ (by omega) (restos rs hs (b + 2) (by omega)).2⟩
      · exact ⟨Or.inr ⟨[], _, hn, hb, .s0110 _, rfl⟩, Or.inr ⟨[], _, hn, hb, .s1011 _, rfl⟩⟩
      · exact ⟨sano2_t 0 b _ (by omega) (restos rs hs b hb).1, sano2_x b _ (restos rs hs 0 rfl).1⟩

/-- **El desfase nace par.** Resto `1` tras el digito 0 del motor, con bit bajo 1. -/
theorem resto1 (rs : List RReg) (h : RsOk rs) : Sano 1 (wt0 (cons true (rencs rs rend))) := by
  cases rs with
  | nil =>
    have e : wt0 (cons true (rencs [] rend)) = digw 0 (digw 1 blank) := by
      have : cons true blank = cons true (cons false blank) := by rw [cons_false_blank]
      simp only [rencs, rend, digw, wt1]; rw [this]
    rw [e]; exact (sano2_t 0 1 _ (by omega) (sano2_t 1 _ _ (by omega) (sano2_blank _))).sano
  | cons r rs =>
    obtain ⟨hr, hs⟩ := ok_tail h
    cases r with
    | x => exact (sano2_t 0 1 _ (by omega) (sano2_t 1 _ _ (by omega) (restos rs hs 2 rfl).2)).sano
    | t d =>
      have hd : d < 3 := hr
      rcases (show d = 0 ∨ d = 1 ∨ d = 2 by omega) with e | e | e <;> subst e
      · exact (sano2_t 0 1 _ (by omega) (sano2_x _ _ (Or.inl ⟨rs, hs, Or.inl rfl⟩))).sano
      · exact Or.inr (Or.inr ⟨0, rencs rs rend, by omega, rfl, rfl⟩)
      · exact (sano2_t 0 1 _ (by omega) (sano2_t 1 _ _ (by omega) (restos rs hs 2 rfl).1)).sano

/-! ## Sitio -/

/-- `L` acepta `n` llamadas. -/
def Sitio (n : Nat) (L : Tape) : Prop := ∃ L', Pn Q0 n L L'

theorem sitio_menos (n m : Nat) (L : Tape) (h : Sitio n L) (hm : m ≤ n) : Sitio m L := by
  obtain ⟨L', h⟩ := h
  rw [show n = m + (n - m) by omega] at h
  obtain ⟨L1, h1, _⟩ := pn_add m (n - m) L L' h
  exact ⟨L1, h1⟩

theorem sitio_t (n : Nat) (L : Tape) (h : Sitio (3 * n) L) : Sitio n (TReg.t1.enc L) := by
  obtain ⟨L', h⟩ := h; exact ⟨_, treg_n .t1 n L L' h⟩

theorem sitio_d (b : Bool) (n : Nat) (L : Tape) (h : Sitio n L) : Sitio n ((TReg.t0 b).enc L) := by
  obtain ⟨L', h⟩ := sitio_menos n ((b.toNat + n) / 2) L h (by cases b <;> simp <;> omega)
  exact ⟨_, treg_n (.t0 b) n L L' h⟩

theorem sitio_usa (n : Nat) (L : Tape) (h : Sitio (n + 1) L) : ∃ L1, Q0 L L1 ∧ Sitio n L1 := by
  obtain ⟨L', L1, h1, h2⟩ := h; exact ⟨L1, h1, L', h2⟩

/-! ## Modo B -/

/-- El transitorio acaba bien: motor en marcha con la celda `1` y, detras, las celdas
del digito mas bajo de la cadena (`0 0 0` si es 0, `0 1` si es 1: `Pie b`), y la derecha sana. -/
def Pie : Bool → Tape → Tape
  | true, L => cons true (cons false (cons true L))
  | false, L => cons true (cons false (cons false (cons false L)))

def Acaba (c : Config) : Prop :=
  ∃ (b : Bool) (L' R' : Tape), Reach c ⟨Pie b L', R', .C⟩ ∧ Sano b.toNat R'

theorem acaba_antes {c c' : Config} (h : Reach c c') (a : Acaba c') : Acaba c := by
  obtain ⟨b, L', R', h1, h2⟩ := a; exact ⟨b, L', R', reach_trans h h1, h2⟩

theorem limpio (rs : List RReg) (h : RsOk rs) (b : Nat) : Sano b (rencs rs rend) := Or.inl ⟨rs, h, Or.inl rfl⟩

theorem bij3_ok (n : Nat) : RsOk (bij3 n) := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    rw [bij3]
    split
    · intro r h; simp at h
    · exact ok_cons (by show (n - 1) % 3 < 3; omega) (ih _ (by omega))

theorem radd_ok : ∀ (rs : List RReg), RsOk rs → ∀ n, RsOk (radd rs n)
  | [], _, n => bij3_ok n
  | r :: rs, h, n => by
    obtain ⟨h1, h2⟩ := ok_tail h
    refine ok_cons ?_ (radd_ok rs h2 _)
    cases r with
    | t d => show (d + n) % 3 < 3; omega
    | x => trivial

/-- El contador alineado no rechaza: una llamada lo deja alineado. -/
theorem rs_llama (rs : List RReg) (h : RsOk rs) : ∃ rs', RsOk rs' ∧ RQ (rencs rs rend) (rencs rs' rend) := by
  obtain ⟨R1, h1, h2⟩ := rchain_n rs h 1
  have h2' : R1 = _ := h2
  subst h2'
  exact ⟨_, radd_ok rs h 1, h1⟩

def cien (L : Tape) : Tape := cons false (cons false (cons true L))

/-- **Modo B.** Cinta izquierda `L 1 0 0`, cabeza en B sobre un contador alineado. -/
theorem modoB : ∀ (k : Nat) (rs : List RReg), rs.length ≤ k → RsOk rs → ∀ L, Sitio (3 ^ (k + 1)) L →
    Acaba ⟨cien L, rencs rs rend, .B⟩ := by
  intro k
  induction k using Nat.strongRecOn with
  | ind k ih =>
  intro rs hlen hok L hL
  have hpos : 1 ≤ 3 ^ (k + 1) := Nat.one_le_pow _ _ (by decide)
  obtain ⟨L1, hq, hL1⟩ := sitio_usa (3 ^ (k + 1) - 1) L (by rw [Nat.sub_add_cancel hpos]; exact hL)
  cases rs with
  | nil =>
    have a := bf L L1 blank hq
    simp only [cons_false_blank] at a
    exact ⟨false, cons true (L1), rencs [.t 0] rend, a, limpio _ (ok_cons (by show 0 < 3; omega) (fun _ h => by simp at h)) _⟩
  | cons r rs =>
    obtain ⟨hr, hs⟩ := ok_tail hok
    simp only [List.length_cons] at hlen
    obtain ⟨k, rfl⟩ : ∃ j, k = j + 1 := ⟨k - 1, by omega⟩
    have p1 : 3 ^ (k + 1 + 1) = 3 * 3 ^ (k + 1) := by rw [Nat.pow_succ]; omega
    have p2 : 3 ^ (k + 1) = 3 * 3 ^ k := by rw [Nat.pow_succ]; omega
    have p3 : 1 ≤ 3 ^ k := Nat.one_le_pow _ _ (by decide)
    -- tras leer un 1 o un 2: queda un digito mas
    have resto : ∀ (q : St) (Y : Tape), (q = .A ∧ Y = cons true (cons true (cons false (cien L)))) ∨
        (q = .D ∧ Y = cons false (cons true (cons false (cons true (cons false (cons true L)))))) →
        Acaba ⟨Y, rencs rs rend, q⟩ := by
      intro q Y hY
      cases rs with
      | nil =>
        have ok1 : RsOk [.t 0] := ok_cons (by show 0 < 3; omega) (fun _ h => by simp at h)
        rcases hY with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · have a := af L L1 blank hq
          simp only [cons_false_blank] at a
          exact ⟨true, cons false (cons true (L1)), rencs [.t 0] rend, a, limpio _ ok1 _⟩
        · have a := df L L1 blank hq
          simp only [cons_false_blank] at a
          exact ⟨true, cons false (cons true (L1)), rencs [.t 0] rend, a, limpio _ ok1 _⟩
      | cons r2 rs2 =>
        obtain ⟨hr2, hs2⟩ := ok_tail hs
        simp only [List.length_cons] at hlen
        cases r2 with
        | x =>
          obtain ⟨k, rfl⟩ : ∃ j, k = j + 1 := ⟨k - 1, by omega⟩
          have p4 : 3 ^ (k + 1) = 3 * 3 ^ k := by rw [Nat.pow_succ]; omega
          have hB : Acaba ⟨cien (TReg.t1.enc ((TReg.t0 false).enc L1)), rencs rs2 rend, .B⟩ :=
            ih k (by omega) rs2 (by omega) hs2 _
              (sitio_t _ _ (sitio_d false _ _ (sitio_menos _ _ _ hL1 (by omega))))
          rcases hY with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
          · exact acaba_antes (ax L L1 _ hq) hB
          · exact acaba_antes (dx L L1 _ hq) hB
        | t d =>
          have hd : d < 3 := hr2
          rcases (show d = 0 ∨ d = 1 ∨ d = 2 by omega) with e | e | e <;> subst e
          · rcases hY with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
            · refine acaba_antes (a0 L _) ?_
              obtain ⟨rs', ho', hq'⟩ := rs_llama rs2 hs2
              rcases hq' with a | a
              · exact acaba_antes (a _) ⟨false, cons true ((TReg.t0 false).enc L1), _, a0rA L L1 _ hq, limpio rs' ho' _⟩
              · exact acaba_antes (a _) ⟨false, cons true ((TReg.t0 false).enc L1), _, a0rD L L1 _ hq, limpio rs' ho' _⟩
            · exact ⟨false, cons true ((TReg.t0 true).enc L), _, d0 L _, limpio rs2 hs2 _⟩
          · rcases hY with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
            · exact ⟨false, cons true ((TReg.t0 false).enc L1), _, a1 L L1 _ hq, limpio rs2 hs2 _⟩
            · exact ⟨false, cons true ((TReg.t0 false).enc L1), _, d1 L L1 _ hq, limpio rs2 hs2 _⟩
          · rcases hY with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
            · exact ⟨true, cons false (cons true (L1)), _, a2 L L1 _ hq, resto1 rs2 hs2⟩
            · exact ⟨true, cons false (cons true (L1)), _, d2 L L1 _ hq, resto1 rs2 hs2⟩
    cases r with
    | x =>
      exact acaba_antes (bx L _) (ih k (by omega) rs (by omega) hs _ (sitio_d false _ _ (sitio_menos _ _ _ hL (by omega))))
    | t d =>
      have hd : d < 3 := hr
      rcases (show d = 0 ∨ d = 1 ∨ d = 2 by omega) with e | e | e <;> subst e
      · exact acaba_antes (b0 L _) (ih k (by omega) rs (by omega) hs _ (sitio_t _ _ (by rw [← p1]; exact hL)))
      · exact acaba_antes (b1 L _) (resto _ _ (Or.inl ⟨rfl, rfl⟩))
      · exact acaba_antes (b2 L _) (resto _ _ (Or.inr ⟨rfl, rfl⟩))

end H122751

#print axioms H122751.modoB
