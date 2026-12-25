import MarCompone

/-! Proyecto de MAR (TecNM), con Claude. **El sitio es capacidad de una cadena de tablas.** La hipotesis `Sitio` de
`MarNace.lean` y `MarCompone.lean` se deduce de la capacidad (`capOK`, de Room.lean del otro equipo) de una cadena de
tablas de tipo 0, via `pchain_n` (Ovf.lean). Para la respuesta D, el frente `0 0` delante de la cadena re-tipada es la
fila `t2 false`, que convierte una cadena de tipo 3 en una de tipo 0. -/

namespace H122751

open TM

theorem sitio_de_cap (rows : List PR) (Z : Tape) (hw : PWF rows) (ht : ∀ r ∈ rows.head?, r.ty = 0) (n : Nat)
    (hc : capOK rows n) : Sitio n (pencs rows Z) := by
  obtain ⟨rs', h⟩ := hc
  exact ⟨_, pchain_n rows 0 hw ht n rs' Z h⟩

theorem pwf_cons (r : PR) (rows : List PR) (h : PWF rows) (ht : ∀ r2 ∈ rows.head?, r2.ty = r.nx) : PWF (r :: rows) := by
  cases rows with
  | nil => trivial
  | cons r2 rs => exact ⟨ht r2 (by simp), h⟩

/-- Respuesta D: si la cadena tras la llamada `Q0d` es una cadena de tablas de tipo 3, la hipotesis de sitio de
`nace_Da`/`nace_Db` es la capacidad de esa cadena con la fila `t2 false` delante. -/
theorem sitio_D (rows : List PR) (Z : Tape) (hw : PWF rows) (ht : ∀ r ∈ rows.head?, r.ty = 3) (n : Nat)
    (hc : capOK (.r (.t2 false) :: rows) n) : Sitio n (cons false (cons false (pencs rows Z))) :=
  sitio_de_cap (.r (.t2 false) :: rows) Z (pwf_cons _ _ hw ht) (fun r hr => by simp at hr; subst hr; rfl) n hc


/-- `nace_Da` con la cadena tras la llamada `Q0d` en el formato del otro equipo: el sitio pasa a ser capacidad. -/
theorem nace_Da_cap (L X : Tape) (rows : List PR) (Z : Tape) (rs : List RReg) (hok : RsOk rs) (h : Brk .D L X)
    (h1 : Q0d X (pencs rows Z)) (hw : PWF rows) (ht : ∀ r ∈ rows.head?, r.ty = 3)
    (hc : capOK (.r (.t2 false) :: rows) (3 ^ (rs.length + 1))) :
    Acaba ⟨L, cons true (wt1 (rencs rs rend)), .A⟩ :=
  nace_Da L X _ rs hok h h1 (sitio_D rows Z hw ht _ hc)

theorem nace_Db_cap (L X : Tape) (rows : List PR) (Z : Tape) (rs : List RReg) (hok : RsOk rs) (h : Brk .D L X)
    (h1 : Q0d X (pencs rows Z)) (hw : PWF rows) (ht : ∀ r ∈ rows.head?, r.ty = 3)
    (hc : capOK (.r (.t2 false) :: rows) (3 ^ (rs.length + 1))) :
    Acaba ⟨L, cons true (wt2 (rencs rs rend)), .A⟩ :=
  nace_Db L X _ rs hok h h1 (sitio_D rows Z hw ht _ hc)

end H122751

#print axioms H122751.sitio_D
#print axioms H122751.nace_Da_cap
#print axioms H122751.nace_Db_cap
