import MarParidad
import Engine

/-! Proyecto de MAR (TecNM), con Claude.
**La paridad decide el digito bajo en el P2 largo.** Cada ciclo del motor hace tres llamadas a la cadena izquierda y una
al contador derecho; por eso (bit bajo + suma de los digitos ternarios) mod 2 no cambia, y al llegar a la celda
desfasada, con todos los digitos en 2, el bit bajo vale justamente esa paridad.
Usa el motor de Engine.lean de fractal-geometry-explorer/busy-beaver-explorer (commit 050be45). -/

namespace H122751

open TM

/-- Digitos ternarios, el mas cercano al motor primero, delante de `S`. -/
def digs : List Nat → Tape → Tape
  | [], S => S
  | d :: ds, S => digw d (digs ds S)

/-- Llamadas que caben antes de que todos los digitos sean 2. -/
def faltan : List Nat → Nat
  | [] => 0
  | d :: ds => (2 - d) + 3 * faltan ds

def suma : List Nat → Nat
  | [] => 0
  | d :: ds => d + suma ds

def Tern (ds : List Nat) : Prop := ∀ d ∈ ds, d < 3

theorem faltan_suma : ∀ ds, Tern ds → (faltan ds + suma ds) % 2 = 0
  | [], _ => rfl
  | d :: ds, h => by
    have h1 : d < 3 := h d (by simp)
    have h2 := faltan_suma ds (fun x hx => h x (by simp [hx]))
    simp only [faltan, suma]; omega

theorem digs_llenos : ∀ (ds : List Nat) (S : Tape), Tern ds →
    Pn RQ (faltan ds) (digs ds S) (digs (List.replicate ds.length 2) S)
  | [], _, _ => rfl
  | d :: ds, S, h => by
    have h1 : d < 3 := h d (by simp)
    have ih := digs_llenos ds S (fun x hx => h x (by simp [hx]))
    have e : (d + faltan (d :: ds)) / 3 = faltan ds := by simp only [faltan]; omega
    have e2 : (d + faltan (d :: ds)) % 3 = 2 := by simp only [faltan]; omega
    have := rdigit_n (faltan (d :: ds)) d (digs ds S) _ h1 (by rw [e]; exact ih)
    rw [e2] at this
    exact this

/-- La cabeza deja `1 0 1` por cada digito 2 que cruza hacia la derecha. -/
def pasos : Nat → Tape → Tape
  | 0, L => L
  | j + 1, L => pasos j (cons true (cons false (cons true L)))

theorem baja : ∀ (j : Nat) (L S : Tape), Reach ⟨L, digs (List.replicate j 2) S, .C⟩ ⟨pasos j L, S, .C⟩
  | 0, _, _ => ⟨0, rfl⟩
  | j + 1, L, S => by
    have h : steps 7 ⟨L, cons true (cons false (cons false (digs (List.replicate j 2) S))), .C⟩ =
      some ⟨cons true (cons false (cons true L)), digs (List.replicate j 2) S, .C⟩ := rfl
    exact reach_trans ⟨7, h⟩ (baja j _ S)

/-- `1 0 1` cruzados sobre la ventana son bloques `110` detras de ella. -/
theorem pasos_wp : ∀ (j i : Nat) (Q : Tape), pasos j (wp (tencs (List.replicate i .t1) Q)) =
    wp (tencs (List.replicate (i + j) .t1) Q)
  | 0, _, _ => rfl
  | j + 1, i, Q => by
    have := pasos_wp j (i + 1) Q
    rw [show i + (j + 1) = i + 1 + j by omega]
    exact this

/-- El motor en `0 1 0`, `ds` a la derecha y luego `S`: si la cadena izquierda acepta las llamadas, la cabeza llega a
`S` en C con la ventana, un bloque `110` por digito y la cadena. -/
theorem llega (ds : List Nat) (hd : Tern ds) (Q Q' S : Tape) (h : Pn Q0 (3 * faltan ds + 2) Q Q') :
    Reach ⟨cons true Q, e010 (digs ds S), .C⟩ ⟨wp (tencs (List.replicate ds.length .t1) Q'), S, .C⟩ := by
  have h2 := one_q2_n _ _ _ h
  obtain ⟨L1, a, b⟩ := pn_add (3 * faltan ds) 2 _ _ h2
  obtain ⟨L2, b1, L3, b2, e⟩ := b
  have e' : L3 = cons true Q' := e
  subst e'
  refine reach_trans (cycles _ _ _ _ _ a (digs_llenos ds S hd)) ?_
  refine reach_trans (eng_010 _ _ _ b1) (reach_trans (eng_110 _ _) (reach_trans (eng_000 _ _ _ b2) ?_))
  have h7 : steps 7 ⟨cons true Q', cons true (cons false (cons false (digs (List.replicate ds.length 2) S))), .C⟩ =
    some ⟨wp Q', digs (List.replicate ds.length 2) S, .C⟩ := rfl
  have := baja ds.length (wp Q') S
  have p := pasos_wp ds.length 0 Q'
  rw [show 0 + ds.length = ds.length by omega] at p
  rw [show wp Q' = wp (tencs (List.replicate 0 .t1) Q') from rfl, p] at this
  exact reach_trans ⟨7, h7⟩ this

theorem tencs_app : ∀ (a b : List TReg) (Z : Tape), tencs (a ++ b) Z = tencs a (tencs b Z)
  | [], _, _ => rfl
  | x :: a, b, Z => by
    show x.enc (tencs (a ++ b) Z) = x.enc (tencs a (tencs b Z))
    rw [tencs_app a b Z]

/-- `i` bloques `110` delante de la cadena multiplican las llamadas por `3 ^ i`. -/
theorem bloques_n : ∀ (i n : Nat) (L L' : Tape), Pn Q0 (3 ^ i * n) L L' →
    Pn Q0 n (tencs (List.replicate i .t1) L) (tencs (List.replicate i .t1) L')
  | 0, n, L, L', h => by
    rw [Nat.pow_zero, Nat.one_mul] at h; exact h
  | i + 1, n, L, L', h => by
    have h2 : Pn Q0 (3 ^ i * (3 * n)) L L' := by
      rw [← Nat.mul_assoc, ← Nat.pow_succ]; exact h
    exact treg_n .t1 n _ _ (bloques_n i (3 * n) L L' h2)

theorem tres_impar : ∀ i : Nat, 3 ^ i % 2 = 1
  | 0 => rfl
  | i + 1 => by have := tres_impar i; rw [Nat.pow_succ]; omega

/-- **La paridad decide el digito bajo.** Cadena: `i` bloques `110`, digito `b`, resto `L`; a la derecha del motor,
los digitos `ds` y luego la celda desfasada `S`. Si `b + suma ds` es par y el resto acepta los acarreos, la cabeza llega a
`S` en C con cinta izquierda «ventana, `i + |ds|` bloques `110`, digito 0, resto». -/
theorem paridad_p2 (ds : List Nat) (hd : Tern ds) (i : Nat) (b : Bool) (L L' S : Tape)
    (hpar : (b.toNat + suma ds) % 2 = 0) (h : Pn Q0 ((b.toNat + 3 ^ i * (3 * faltan ds + 2)) / 2) L L') :
    Reach ⟨cons true (tencs (List.replicate i .t1) ((TReg.t0 b).enc L)), e010 (digs ds S), .C⟩
      ⟨wp (tencs (List.replicate (i + ds.length) .t1) ((TReg.t0 false).enc L')), S, .C⟩ := by
  have hs := faltan_suma ds hd
  have h3 : (3 ^ i * (3 * faltan ds + 2)) % 2 = faltan ds % 2 := by
    rw [Nat.mul_mod, tres_impar i]; omega
  have h1 := treg_n (.t0 b) (3 ^ i * (3 * faltan ds + 2)) L L' h
  have e : (TReg.t0 b).upd (3 ^ i * (3 * faltan ds + 2)) = .t0 false := by
    simp only [TReg.upd]
    have : (b.toNat + 3 ^ i * (3 * faltan ds + 2)) % 2 = 0 := by omega
    rw [this]; rfl
  rw [e] at h1
  have := llega ds hd _ _ S (bloques_n i _ _ _ h1)
  rw [← tencs_app, List.replicate_append_replicate, Nat.add_comm] at this
  exact this

/-- Con la cota de sitio, ese P2 largo es inofensivo aunque la cadena este llena. -/
theorem paridad_vuelve (ds : List Nat) (hd : Tern ds) (i k : Nat) (b : Bool) (rs : List TReg) (L Z R : Tape)
    (hpar : (b.toNat + suma ds) % 2 = 0) (hq : OnlyQ0 rs) (hk : 4 * (nT rs + (i + ds.length)) + 2 ≤ k)
    (h : Pn Q0 ((b.toNat + 3 ^ i * (3 * faltan ds + 2)) / 2) L (tencs rs (dones k (wo (wz Z))))) :
    ∃ l' s, Reach ⟨cons true (tencs (List.replicate i .t1) ((TReg.t0 b).enc L)),
        e010 (digs ds (cons false (cons true (cons true R)))), .C⟩ ⟨l', cons true (cons true (cons true R)), s⟩ ∧
      Fin l' s := by
  have h1 := paridad_p2 ds hd i b L _ (cons false (cons true (cons true R))) hpar h
  obtain ⟨n, l', s, _, h2, h3⟩ := ceroShape_vuelve _ R ⟨i + ds.length, k, rs, Z, hq, hk, by
    rw [cero, tencs_app]⟩
  exact ⟨l', s, reach_trans h1 ⟨n, h2⟩, h3⟩

/-- Lo mismo tras un bloque `1 0 1 0`: si los digitos que le siguen suman par, tras `faltan ds / 2` llamadas la
siguiente llega a `S` dejando un digito 0 bajo los bloques, sea cual sea la cinta izquierda. -/
theorem paridad_x (d : Nat) (ds : List Nat) (hd : Tern (d :: ds)) (S : Tape) (hpar : suma (d :: ds) % 2 = 0) :
    Pn RQ (faltan (d :: ds) / 2) (wx (digs (d :: ds) S)) (wx (digs (List.replicate (ds.length + 1) 2) S)) ∧
    ∀ L, Reach ⟨cons true L, wx (digs (List.replicate (ds.length + 1) 2) S), .C⟩
      ⟨wp (tencs (List.replicate ds.length .t1) ((TReg.t0 false).enc L)), S, .C⟩ := by
  have hs := faltan_suma _ hd
  refine ⟨rx_n _ _ _ ?_, ?_⟩
  · rw [show 2 * (faltan (d :: ds) / 2) = faltan (d :: ds) by omega]
    exact digs_llenos _ S hd
  · intro L
    have h4 : steps 11 ⟨cons true L, wx (digs (List.replicate (ds.length + 1) 2) S), .C⟩ =
      some ⟨wp ((TReg.t0 false).enc L), digs (List.replicate ds.length 2) S, .C⟩ := rfl
    have t := baja ds.length (wp ((TReg.t0 false).enc L)) S
    have p := pasos_wp ds.length 0 ((TReg.t0 false).enc L)
    rw [show 0 + ds.length = ds.length by omega] at p
    rw [show wp ((TReg.t0 false).enc L) = wp (tencs (List.replicate 0 .t1) ((TReg.t0 false).enc L)) from rfl, p] at t
    exact reach_trans ⟨11, h4⟩ t

end H122751

#print axioms H122751.paridad_p2
#print axioms H122751.paridad_vuelve
#print axioms H122751.paridad_x
