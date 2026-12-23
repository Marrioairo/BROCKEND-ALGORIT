import MarDesfase

/-! Proyecto de MAR (TecNM), con Claude. **El barrido en modo B.** En el caso D-c del transitorio, la cabeza entra en
el contador derecho en estado B con las tres celdas `1 0 0` a su izquierda. Este archivo demuestra, para toda
longitud, la regla que `relectura/desf3.py` calcula hasta 5 tokens:
- `pasa0`, `pasax`: el barrido cruza un digito 0 (`0 1 0`) o un bloque x2 (`1 0 1 0`) y vuelve a la misma forma;
- `para_1110`: sobre el desfase `1 1 1 0` la maquina se detiene en dos pasos;
- `barrido`, `alto_tras_ceros`: con cualquier sucesion de digitos 0 y bloques delante, el barrido los cruza todos y
  la maquina se detiene en el `1 1 1 0`.
-/

namespace H122751

open TM

/-- Las tres celdas `1 0 0` a la izquierda de la cabeza (la mas cercana primero). -/
def iz100 (L : Tape) : Tape := cons false (cons false (cons true L))

theorem pasa0 (L R : Tape) :
    steps 7 ⟨iz100 L, wt0 R, .B⟩ = some ⟨iz100 (cons false (cons true (cons true L))), R, .B⟩ := rfl

theorem pasax (L R : Tape) :
    steps 4 ⟨iz100 L, wx R, .B⟩ = some ⟨iz100 (cons false (cons false (cons false (cons true L)))), R, .B⟩ := rfl

theorem para_1110 (L R : Tape) :
    ∃ c', steps 2 ⟨iz100 L, cons true (wt1 R), .B⟩ = some c' ∧ step c' = none := ⟨_, rfl, rfl⟩

/-- Una sucesion de digitos 0 (`false`) y bloques x2 (`true`) delante de `R`. -/
def cerosX : List Bool → Tape → Tape
  | [], R => R
  | false :: ws, R => wt0 (cerosX ws R)
  | true :: ws, R => wx (cerosX ws R)

theorem barrido : ∀ (ws : List Bool) (L R : Tape),
    ∃ n L', steps n ⟨iz100 L, cerosX ws R, .B⟩ = some ⟨iz100 L', R, .B⟩
  | [], L, R => ⟨0, L, rfl⟩
  | false :: ws, L, R => by
    obtain ⟨n, L', h⟩ := barrido ws (cons false (cons true (cons true L))) R
    exact ⟨_, L', sx (pasa0 L (cerosX ws R)) h⟩
  | true :: ws, L, R => by
    obtain ⟨n, L', h⟩ := barrido ws (cons false (cons false (cons false (cons true L)))) R
    exact ⟨_, L', sx (pasax L (cerosX ws R)) h⟩

/-- **El alto del caso D-c, para toda longitud**: con digitos 0 y bloques delante de un `1 1 1 0`, se detiene. -/
theorem alto_tras_ceros (ws : List Bool) (L R : Tape) :
    ∃ n c', steps n ⟨iz100 L, cerosX ws (cons true (wt1 R)), .B⟩ = some c' ∧ step c' = none := by
  obtain ⟨n, L', h⟩ := barrido ws L (cons true (wt1 R))
  obtain ⟨c', h2, h3⟩ := para_1110 L' R
  exact ⟨_, c', sx h h2, h3⟩

end H122751

#print axioms H122751.barrido
#print axioms H122751.alto_tras_ceros
