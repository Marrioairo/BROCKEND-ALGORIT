import MarNace

/-! Proyecto de MAR (TecNM), con Claude.
**El transitorio tras un desbordamiento, compuesto** (7 de los 9 casos). El motor hace la llamada que desborda
desde la celda `1` de su pie; el contador derecho esta alineado (`rencs rs rend`). La cadena responde a esa llamada
segun `Brk` y despues sigue el protocolo `Q0d` (respuesta D) o `Q2` (respuestas F y C), como en Break.lean y ReType.lean
de fractal-geometry-explorer/busy-beaver-explorer (commit 050be45).
Conclusion `Acaba`: el motor vuelve a marchar y la derecha es `Sano`, es decir alineada o con un desfase de paridad par.
Hipotesis explicita de sitio (solo respuesta D y contador que empieza por un bloque x2): la cadena re-tipada, con las
dos celdas `0 0` que deja el transitorio delante, acepta `3^(longitud del contador + 1)` llamadas de tipo Q0. -/

namespace H122751

open TM

theorem ok1 : RsOk [.t 0] := ok_cons (by show 0 < 3; omega) (fun _ h => by simp at h)

/-- Tras la respuesta D, el motor lee el primer token del contador con la cadena izquierda en una de las dos formas
locales que dejan las fases a y b. -/
theorem nace_D_tok (X X1 : Tape) (rs : List RReg) (hok : RsOk rs) (h1 : Q0d X X1)
    (hs : Sitio (3 ^ (rs.length + 1)) (cons false (cons false X1))) :
    Acaba ⟨cons true (cons true (cons false (cons false X))), rencs rs rend, .A⟩ ∧
    Acaba ⟨cons false (cons true (cons false (cons true X))), rencs rs rend, .D⟩ := by
  cases rs with
  | nil =>
    have a := D3f X X1 blank h1
    have b := D4f X X1 blank h1
    simp only [cons_false_blank] at a b
    exact ⟨⟨true, X1, rencs [.t 0] rend, a, limpio _ ok1 _⟩, ⟨true, X1, rencs [.t 0] rend, b, limpio _ ok1 _⟩⟩
  | cons r rs2 =>
    obtain ⟨hr, hs2⟩ := ok_tail hok
    cases r with
    | x =>
      have hB : Acaba ⟨cien (TReg.t1.enc (cons false (cons false X1))), rencs rs2 rend, .B⟩ :=
        modoB rs2.length rs2 (Nat.le_refl _) hs2 _ (sitio_t _ _ (by
          rw [show 3 * 3 ^ (rs2.length + 1) = 3 ^ ((RReg.x :: rs2).length + 1) by
            simp only [List.length_cons, Nat.pow_succ]; omega]; exact hs))
      exact ⟨acaba_antes (D3x X X1 _ h1) hB, acaba_antes (D4x X X1 _ h1) hB⟩
    | t d =>
      have hd : d < 3 := hr
      rcases (show d = 0 ∨ d = 1 ∨ d = 2 by omega) with e | e | e <;> subst e
      · refine ⟨acaba_antes (D30 X _) ?_, ⟨false, _, _, D40 X _, limpio rs2 hs2 _⟩⟩
        obtain ⟨rs', ho', hq'⟩ := rs_llama rs2 hs2
        rcases hq' with a | a
        · exact acaba_antes (a _) ⟨false, _, _, D5rA X X1 _ h1, limpio rs' ho' _⟩
        · exact acaba_antes (a _) ⟨false, _, _, D5rD X X1 _ h1, limpio rs' ho' _⟩
      · exact ⟨⟨false, _, _, D31 X X1 _ h1, limpio rs2 hs2 _⟩, ⟨false, _, _, D41 X X1 _ h1, limpio rs2 hs2 _⟩⟩
      · exact ⟨⟨true, X1, _, D32 X X1 _ h1, resto1 rs2 hs2⟩, ⟨true, X1, _, D42 X X1 _ h1, resto1 rs2 hs2⟩⟩

/-- Respuesta D, fase a (palabra `1 1 0`). -/
theorem nace_Da (L X X1 : Tape) (rs : List RReg) (hok : RsOk rs) (h : Brk .D L X) (h1 : Q0d X X1)
    (hs : Sitio (3 ^ (rs.length + 1)) (cons false (cons false X1))) :
    Acaba ⟨L, cons true (wt1 (rencs rs rend)), .A⟩ :=
  acaba_antes (D_a L X _ h) (nace_D_tok X X1 rs hok h1 hs).1

/-- Respuesta D, fase b (palabra `1 0 0`). -/
theorem nace_Db (L X X1 : Tape) (rs : List RReg) (hok : RsOk rs) (h : Brk .D L X) (h1 : Q0d X X1)
    (hs : Sitio (3 ^ (rs.length + 1)) (cons false (cons false X1))) :
    Acaba ⟨L, cons true (wt2 (rencs rs rend)), .A⟩ :=
  acaba_antes (D_b L X _ h) (nace_D_tok X X1 rs hok h1 hs).2

/-- Respuesta F, fase a. -/
theorem nace_Fa (L X X1 X2 : Tape) (rs : List RReg) (hok : RsOk rs) (h : Brk .F L X) (h1 : Q2 X X1) (h2 : Q2 X1 X2) :
    Acaba ⟨L, cons true (wt1 (rencs rs rend)), .A⟩ :=
  ⟨false, _, _, F_a L X X1 X2 _ h h1 h2, limpio rs hok _⟩

/-- Respuesta C, fase a. -/
theorem nace_Ca (L X X1 X2 : Tape) (rs : List RReg) (hok : RsOk rs) (h : Brk .C L X) (h1 : Q2 X X1) (h2 : Q2 X1 X2) :
    Acaba ⟨L, cons true (wt1 (rencs rs rend)), .A⟩ :=
  ⟨false, _, _, C_a L X X1 X2 _ h h1 h2, limpio rs hok _⟩

/-- Respuesta F, fase c (palabra `0 1 0`): una llamada al contador derecho, que nunca la rechaza. -/
theorem nace_Fc (L X X1 X2 : Tape) (rs : List RReg) (hok : RsOk rs) (h : Brk .F L X) (h1 : Q2 X X1) (h2 : Q2 X1 X2) :
    Acaba ⟨L, cons true (wt0 (rencs rs rend)), .D⟩ := by
  refine acaba_antes (F_c L X _ h) ?_
  obtain ⟨rs', ho', hq'⟩ := rs_llama rs hok
  rcases hq' with a | a
  · exact acaba_antes (a _) ⟨false, _, _, F5rA X X1 X2 _ h1 h2, limpio rs' ho' _⟩
  · exact acaba_antes (a _) ⟨false, _, _, F5rD X X1 X2 _ h1 h2, limpio rs' ho' _⟩

/-- Respuesta C, fase c. -/
theorem nace_Cc (L X X1 : Tape) (rs : List RReg) (hok : RsOk rs) (h : Brk .C L X) (h1 : Q2 X X1) :
    Acaba ⟨L, cons true (wt0 (rencs rs rend)), .D⟩ :=
  ⟨false, _, _, C_c L X X1 _ h h1, limpio rs hok _⟩

/-- Respuesta D, fase c, si la primera celda de la cadena devuelta es 0 (generado por gen_nace.py). -/
theorem D_c0 (L Xp R : Tape) (h : Brk .D L (cons false (Xp))) :
    Reach ⟨L, cons true (cons false (cons true (cons false (R)))), .D⟩
      ⟨cons false (cons false (cons true (cons false (cons true (Xp))))), R, .B⟩ := by
  exact reach_trans (⟨1, rfl⟩ : Reach ⟨L, cons true (cons false (cons true (cons false (R)))), .D⟩ ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (R))))), .D⟩) (reach_trans (h.1 (cons false (cons false (cons true (cons false (R)))))) (reach_trans (⟨1, rfl⟩ : Reach ⟨L, cons false (cons false (cons true (cons false (R)))), .B⟩ ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (R))))), .C⟩) (reach_trans (h.2 (cons false (cons false (cons true (cons false (R)))))) ((⟨8, rfl⟩ : Reach ⟨cons false (Xp), cons false (cons false (cons true (cons false (R)))), .D⟩ ⟨cons false (cons false (cons true (cons false (cons true (Xp))))), R, .B⟩)))))

/-- Respuesta D, fase c. Hipotesis explicita: la cadena re-tipada `X` empieza (junto al motor) por una celda 0; asi
empiezan todas las filas de tipo 3 (`t6`, `t7`), que son las que pueden encabezarla tras la respuesta D. Y sitio para
el modo B. -/
theorem nace_Dc (L Xp : Tape) (rs : List RReg) (hok : RsOk rs) (h : Brk .D L (cons false Xp))
    (hs : Sitio (3 ^ (rs.length + 1)) (cons false (cons true Xp))) :
    Acaba ⟨L, cons true (wt0 (rencs rs rend)), .D⟩ :=
  acaba_antes (D_c0 L Xp _ h) (modoB rs.length rs (Nat.le_refl _) hok _ hs)

/-- Las filas de tipo 3 empiezan por 0. -/
theorem tipo3_cero (r : TReg) (hr : r.ty = 3) (Y : Tape) : ∃ Xp, r.enc Y = cons false Xp := by
  cases r <;> simp only [TReg.ty] at hr <;> first | omega | (rename_i b; cases b) | skip
  all_goals exact ⟨_, rfl⟩

end H122751

#print axioms H122751.nace_Da
#print axioms H122751.nace_Db
#print axioms H122751.nace_Fa
#print axioms H122751.nace_Ca
#print axioms H122751.nace_Fc
#print axioms H122751.nace_Cc
#print axioms H122751.nace_Dc
#print axioms H122751.tipo3_cero
