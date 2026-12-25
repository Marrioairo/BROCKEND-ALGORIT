import MarSuma

/-! Proyecto de MAR (TecNM), con Claude. Un bloque x2 al principio del contador derecho, con el motor sobre el,
pasa a la cadena izquierda como un digito 0, sin llamar a la izquierda (paso local). -/

namespace H122751

open TM

theorem xpaso (L R : Tape) :
    Reach ⟨cons true (L), cons true (cons false (cons true (cons false (R)))), .C⟩
      ⟨cons true (cons false (cons false (cons false (cons true (L))))), R, .C⟩ := by
  exact (⟨4, rfl⟩ : Reach ⟨cons true (L), cons true (cons false (cons true (cons false (R)))), .C⟩ ⟨cons true (cons false (cons false (cons false (cons true (L))))), R, .C⟩)

def wxs : Nat → Tape → Tape
  | 0, R => R
  | n + 1, R => wx (wxs n R)

/-- `n` digitos 0 (fila `1 0 0 0`) en la cadena izquierda, el primero mas lejos del motor. -/
def ceros : Nat → Tape → Tape
  | 0, L => L
  | n + 1, L => ceros n ((TReg.t0 false).enc L)

/-- `n` bloques x2 iniciales pasan a la izquierda como `n` digitos 0. -/
theorem xs_pasan : ∀ (n : Nat) (L R : Tape),
    Reach ⟨cons true L, wxs n R, .C⟩ ⟨cons true (ceros n L), R, .C⟩
  | 0, _, _ => ⟨0, rfl⟩
  | n + 1, L, R => reach_trans (xpaso L (wxs n R)) (xs_pasan n _ R)

end H122751

#print axioms H122751.xs_pasan
