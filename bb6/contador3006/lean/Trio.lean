import Macro

/-!
# 3006: el trio de unos junto al defecto activo (pieza A)

MAR (TecNM).  Escrito por `py/gen_trio.py` con `bbtools.symtm.prove` (del otro equipo); no editar a mano.
Usa `Machine.lean` y la biblioteca `TM` del otro equipo.

La senal llega al defecto activo `0` con cuatro unos a su izquierda: `V 0 1 1 1 1 0 0 A> 1 (10)^(Y+2) 1 R`.
* `trio_dos_copias`: `V = L <k+2>`; si L devuelve las dos senales estandar, D sale por la derecha.
* `trio_una_copia`: `V = L S <1>`; si L devuelve las dos senales, la maquina para.
* `trio_borde_para`: `V = 0^inf <1>`: para.  `trio1_tras0`, `trio1_tras1`: `V = L <j+2> 0 <1>` o
  `L <j+2> 1 <1>`: D sale por la derecha.
Las hipotesis h1, h2 dicen que L, al recibir la senal `A> 1 (10)^P 1 W`, la devuelve como `D> W`: es lo que
hacen `turn0'`, `turn1'` y `dpass` con `dunit'` de Macro.lean.  Que eso pase siempre en la corrida real no
esta demostrado aqui.
-/

namespace H3006

open TM

/-- Dos copias o mas: la senal llega al trio y sale a L en forma estandar; el trio ya no esta. -/
theorem trio2_f0 (Y k : Nat) (L R : Tape) :
    steps (2 * k + 27) ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (rep (k + 2) [false, true] (L)))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨L, cons true (rep (k + 2) [true, false] (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))), .A⟩ := by
  have h0 : steps 20 ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (rep (k + 2) [false, true] (L)))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨cons true (cons false (cons true (rep (k + 2) [false, true] (L)))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ := rfl
  have h1 : steps 3 ⟨cons true (cons false (cons true (rep (k + 2) [false, true] (L)))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ = some ⟨rep (k + 2) [false, true] (L), cons true (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R)))))))))), .A⟩ := rfl
  have c2 : ∀ L R : Tape, steps 2 ⟨app [false, true] L, app [true] R, .A⟩ = some ⟨L, app [true] (app [true, false] R), .A⟩ := fun _ _ => rfl
  have g2 : ∀ (n : Nat) (L R : Tape), steps (n * 2) ⟨rep n [false, true] L, (cons true (R)), .A⟩ = some ⟨L, (cons true (rep n [true, false] R)), .A⟩ := fun n => cross_l trans c2 n
  have h2 : steps ((k + 2) * 2) ⟨rep (k + 2) [false, true] (L), cons true (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R)))))))))), .A⟩ = some ⟨L, cons true (rep (k + 2) [true, false] (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))), .A⟩ :=
    g2 (k + 2) (L) (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))
  exact steps_congr trans (a := 20 + (3 + ((k + 2) * 2))) (by omega) (steps_seq trans h0 (steps_seq trans h1 (h2)))

/-- Dos copias o mas: D vuelve (L se quedo con `1 (10)^(k+2) 1`) y manda otra senal estandar a L. -/
theorem trio2_f1 (Y : Nat) (L R : Tape) :
    steps (10) ⟨L, cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R)))))))), .D⟩ = some ⟨L, cons true (cons true (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R)))))))), .A⟩ := by
  have h0 : steps 10 ⟨L, cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R)))))))), .D⟩ = some ⟨L, cons true (cons true (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R)))))))), .A⟩ := rfl
  exact steps_congr trans (a := 10) (by omega) (h0)

/-- Dos copias o mas: D vuelve (L se quedo con `1 (10)^2 1`) y sale por la derecha, como en `dunit`. -/
theorem trio2_f2 (Y : Nat) (L R : Tape) :
    steps (2 * Y + 5) ⟨L, rep (Y + 2) [true, false] (cons true (R)), .D⟩ = some ⟨cons false (rep (Y) [true, false] (cons false (cons true (cons true (cons false (L)))))), R, .D⟩ := by
  have h0 : steps 4 ⟨L, rep (Y + 2) [true, false] (cons true (R)), .D⟩ = some ⟨cons false (cons true (cons true (cons false (L)))), rep (Y) [true, false] (cons true (R)), .E⟩ := rfl
  have c1 : ∀ L R : Tape, steps 2 ⟨app [] L, app [true, false] R, .E⟩ = some ⟨app [] (app [true, false] L), R, .E⟩ := fun _ _ => rfl
  have g1 : ∀ (n : Nat) (L R : Tape), steps (n * 2) ⟨(L), rep n [true, false] R, .E⟩ = some ⟨(rep n [true, false] L), R, .E⟩ := fun n => cross_r trans c1 n
  have h1 : steps ((Y) * 2) ⟨cons false (cons true (cons true (cons false (L)))), rep (Y) [true, false] (cons true (R)), .E⟩ = some ⟨rep (Y) [true, false] (cons false (cons true (cons true (cons false (L))))), cons true (R), .E⟩ :=
    g1 (Y) (cons false (cons true (cons true (cons false (L))))) (cons true (R))
  have h2 : steps 1 ⟨rep (Y) [true, false] (cons false (cons true (cons true (cons false (L))))), cons true (R), .E⟩ = some ⟨cons false (rep (Y) [true, false] (cons false (cons true (cons true (cons false (L)))))), R, .D⟩ := rfl
  exact steps_congr trans (a := 4 + ((Y) * 2 + (1))) (by omega) (steps_seq trans h0 (steps_seq trans h1 (h2)))

/-- Una copia detras de S: la senal sale a L en forma estandar. -/
theorem trio1_f0 (Y : Nat) (L R : Tape) :
    steps (46) ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (cons false (cons false (cons true (cons true (cons false (L)))))))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨L, cons true (cons true (cons false (cons true (cons false (cons true (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))))))))), .A⟩ := by
  have h0 : steps 20 ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (cons false (cons false (cons true (cons true (cons false (L)))))))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨cons true (cons false (cons true (cons false (cons true (cons false (cons false (cons true (cons true (cons false (L)))))))))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ := rfl
  have h1 : steps 20 ⟨cons true (cons false (cons true (cons false (cons true (cons false (cons false (cons true (cons true (cons false (L)))))))))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ = some ⟨cons false (cons true (cons false (cons true (L)))), cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))))), .D⟩ := rfl
  have h2 : steps 6 ⟨cons false (cons true (cons false (cons true (L)))), cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))))), .D⟩ = some ⟨L, cons true (cons true (cons false (cons true (cons false (cons true (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))))))))), .A⟩ := rfl
  exact steps_congr trans (a := 20 + (20 + (6))) (by omega) (steps_seq trans h0 (steps_seq trans h1 (h2)))

/-- Una copia detras de S: D vuelve (L se quedo con `1 (10)^2 1`) y manda otra senal estandar a L. -/
theorem trio1_f1 (Y : Nat) (L R : Tape) :
    steps (32) ⟨L, cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))), .D⟩ = some ⟨L, cons true (cons true (cons false (cons true (cons false (cons true (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))))), .A⟩ := by
  have h0 : steps 20 ⟨L, cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))), .D⟩ = some ⟨cons true (cons true (L)), cons false (cons false (cons false (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))), .D⟩ := rfl
  have h1 : steps 12 ⟨cons true (cons true (L)), cons false (cons false (cons false (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))), .D⟩ = some ⟨L, cons true (cons true (cons false (cons true (cons false (cons true (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))))), .A⟩ := rfl
  exact steps_congr trans (a := 20 + (12)) (by omega) (steps_seq trans h0 (h1))

/-- Una copia detras de S: D vuelve otra vez y la maquina llega a F leyendo 1 (para). -/
theorem trio1_f2 (Y : Nat) (L R : Tape) :
    steps (3) ⟨L, cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))), .D⟩ = some ⟨cons true (cons true (cons false (L))), rep (Y + 2) [true, false] (cons true (R)), .F⟩ := by
  have h0 : steps 3 ⟨L, cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))), .D⟩ = some ⟨cons true (cons true (cons false (L))), rep (Y + 2) [true, false] (cons true (R)), .F⟩ := rfl
  exact steps_congr trans (a := 3) (by omega) (h0)

/-- Una copia en el borde izquierdo de la cinta: para, para todo Y y R. -/
theorem trio1_borde (Y : Nat) (R : Tape) :
    steps (99) ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (blank))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (blank)))))))))))))))), rep (Y + 2) [true, false] (cons true (R)), .F⟩ := by
  have h0 : steps 20 ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (blank))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨cons true (cons false (cons true (cons false (cons true (blank))))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ := rfl
  have h1 : steps 20 ⟨cons true (cons false (cons true (cons false (cons true (blank))))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ = some ⟨cons true (cons false (cons false (cons true (cons false (cons true (blank)))))), cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))), .C⟩ := rfl
  have h2 : steps 20 ⟨cons true (cons false (cons false (cons true (cons false (cons true (blank)))))), cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))), .C⟩ = some ⟨cons true (cons true (cons false (cons true (cons false (cons true (blank)))))), cons true (cons true (cons false (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))), .A⟩ := rfl
  have h3 : steps 20 ⟨cons true (cons true (cons false (cons true (cons false (cons true (blank)))))), cons true (cons true (cons false (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))), .A⟩ = some ⟨cons true (blank), cons false (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))))))))))), .C⟩ := rfl
  have h4 : steps 19 ⟨cons true (blank), cons false (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))))))))))), .C⟩ = some ⟨cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (blank)))))))))))))))), rep (Y + 2) [true, false] (cons true (R)), .F⟩ := rfl
  exact steps_congr trans (a := 20 + (20 + (20 + (20 + (19))))) (by omega) (steps_seq trans h0 (steps_seq trans h1 (steps_seq trans h2 (steps_seq trans h3 (h4)))))

/-- Una copia detras de un defecto `0` con bloque j+2 delante: D sale por la derecha (no para). -/
theorem trio1_tras0 (Y j : Nat) (L R : Tape) :
    steps (2 * Y + 82) ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (cons false (rep (j + 2) [false, true] (L))))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨cons false (rep (Y) [true, false] (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (rep (j) [false, true] (L)))))))))))))))))))))), R, .D⟩ := by
  have h0 : steps 20 ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (cons false (rep (j + 2) [false, true] (L))))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨cons true (cons false (cons true (cons false (cons true (cons false (rep (j + 2) [false, true] (L))))))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ := rfl
  have h1 : steps 20 ⟨cons true (cons false (cons true (cons false (cons true (cons false (rep (j + 2) [false, true] (L))))))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ = some ⟨cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L))))))), cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))), .E⟩ := rfl
  have h2 : steps 20 ⟨cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L))))))), cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))), .E⟩ = some ⟨cons true (cons true (rep (j) [false, true] (L))), cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))))))))), .E⟩ := rfl
  have h3 : steps 20 ⟨cons true (cons true (rep (j) [false, true] (L))), cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))))))))), .E⟩ = some ⟨cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (rep (j) [false, true] (L))))))))))))))))))), cons false (rep (Y) [true, false] (cons true (R))), .F⟩ := rfl
  have h4 : steps 1 ⟨cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (rep (j) [false, true] (L))))))))))))))))))), cons false (rep (Y) [true, false] (cons true (R))), .F⟩ = some ⟨cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (rep (j) [false, true] (L)))))))))))))))))))), rep (Y) [true, false] (cons true (R)), .E⟩ := rfl
  have c5 : ∀ L R : Tape, steps 2 ⟨app [] L, app [true, false] R, .E⟩ = some ⟨app [] (app [true, false] L), R, .E⟩ := fun _ _ => rfl
  have g5 : ∀ (n : Nat) (L R : Tape), steps (n * 2) ⟨(L), rep n [true, false] R, .E⟩ = some ⟨(rep n [true, false] L), R, .E⟩ := fun n => cross_r trans c5 n
  have h5 : steps ((Y) * 2) ⟨cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (rep (j) [false, true] (L)))))))))))))))))))), rep (Y) [true, false] (cons true (R)), .E⟩ = some ⟨rep (Y) [true, false] (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (rep (j) [false, true] (L))))))))))))))))))))), cons true (R), .E⟩ :=
    g5 (Y) (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (rep (j) [false, true] (L))))))))))))))))))))) (cons true (R))
  have h6 : steps 1 ⟨rep (Y) [true, false] (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (rep (j) [false, true] (L))))))))))))))))))))), cons true (R), .E⟩ = some ⟨cons false (rep (Y) [true, false] (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (rep (j) [false, true] (L)))))))))))))))))))))), R, .D⟩ := rfl
  exact steps_congr trans (a := 20 + (20 + (20 + (20 + (1 + ((Y) * 2 + (1))))))) (by omega) (steps_seq trans h0 (steps_seq trans h1 (steps_seq trans h2 (steps_seq trans h3 (steps_seq trans h4 (steps_seq trans h5 (h6)))))))

/-- Una copia detras de un defecto `1` con bloque j+2 delante: D sale por la derecha (no para). -/
theorem trio1_tras1 (Y j : Nat) (L R : Tape) :
    steps (2 * Y + 74) ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (cons true (rep (j + 2) [false, true] (L))))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨cons false (rep (Y) [true, false] (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L)))))))))))))))))))))), R, .D⟩ := by
  have h0 : steps 20 ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (cons true (rep (j + 2) [false, true] (L))))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨cons true (cons false (cons true (cons false (cons true (cons true (rep (j + 2) [false, true] (L))))))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ := rfl
  have h1 : steps 20 ⟨cons true (cons false (cons true (cons false (cons true (cons true (rep (j + 2) [false, true] (L))))))), cons false (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ = some ⟨cons true (cons false (cons true (cons false (cons true (cons false (rep (j + 2) [false, true] (L))))))), cons false (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ := rfl
  have h2 : steps 20 ⟨cons true (cons false (cons true (cons false (cons true (cons false (rep (j + 2) [false, true] (L))))))), cons false (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))), .E⟩ = some ⟨cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L))))))), cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))))), .E⟩ := rfl
  have h3 : steps 13 ⟨cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L))))))), cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))))), .E⟩ = some ⟨cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L)))))))))))))))))))), rep (Y) [true, false] (cons true (R)), .E⟩ := rfl
  have c4 : ∀ L R : Tape, steps 2 ⟨app [] L, app [true, false] R, .E⟩ = some ⟨app [] (app [true, false] L), R, .E⟩ := fun _ _ => rfl
  have g4 : ∀ (n : Nat) (L R : Tape), steps (n * 2) ⟨(L), rep n [true, false] R, .E⟩ = some ⟨(rep n [true, false] L), R, .E⟩ := fun n => cross_r trans c4 n
  have h4 : steps ((Y) * 2) ⟨cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L)))))))))))))))))))), rep (Y) [true, false] (cons true (R)), .E⟩ = some ⟨rep (Y) [true, false] (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L))))))))))))))))))))), cons true (R), .E⟩ :=
    g4 (Y) (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L))))))))))))))))))))) (cons true (R))
  have h5 : steps 1 ⟨rep (Y) [true, false] (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L))))))))))))))))))))), cons true (R), .E⟩ = some ⟨cons false (rep (Y) [true, false] (cons false (cons true (cons true (cons false (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons true (rep (j) [false, true] (L)))))))))))))))))))))), R, .D⟩ := rfl
  exact steps_congr trans (a := 20 + (20 + (20 + (13 + ((Y) * 2 + (1)))))) (by omega) (steps_seq trans h0 (steps_seq trans h1 (steps_seq trans h2 (steps_seq trans h3 (steps_seq trans h4 (h5))))))

/-- La pieza (A): con dos copias o mas (`<k+2>`) delante del `0` aislado, si L devuelve las dos senales estandar que recibe (h1, h2), D sale por la derecha y el trio no para la maquina. -/
theorem trio_dos_copias (Y k : Nat) (L R L1 L2 : Tape) (n1 n2 : Nat)
    (h1 : steps n1 ⟨L, cons true (rep (k + 2) [true, false] (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))), .A⟩ = some ⟨L1, cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R)))))))), .D⟩)
    (h2 : steps n2 ⟨L1, cons true (cons true (cons false (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R)))))))), .A⟩ = some ⟨L2, rep (Y + 2) [true, false] (cons true (R)), .D⟩) :
    steps ((2 * k + 27) + n1 + (10) + n2 + (2 * Y + 5)) ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (rep (k + 2) [false, true] (L)))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ = some ⟨cons false (rep (Y) [true, false] (cons false (cons true (cons true (cons false (L2)))))), R, .D⟩ := by
  have a := trio2_f0 (Y := Y) (k := k) (L := L) (R := R)
  have b := trio2_f1 (Y := Y) (L := L1) (R := R)
  have c := trio2_f2 (Y := Y) (L := L2) (R := R)
  exact steps_congr trans (by omega)
    (steps_seq trans a (steps_seq trans h1 (steps_seq trans b (steps_seq trans h2 c))))

/-- El contraste: con una sola copia detras de `S`, si L devuelve las dos senales, la maquina para. -/
theorem trio_una_copia (Y : Nat) (L R L1 L2 : Tape) (n1 n2 : Nat)
    (h1 : steps n1 ⟨L, cons true (cons true (cons false (cons true (cons false (cons true (cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))))))))), .A⟩ = some ⟨L1, cons true (cons false (cons true (cons false (cons true (cons false (cons true (cons false (cons false (rep (Y + 2) [true, false] (cons true (R))))))))))), .D⟩)
    (h2 : steps n2 ⟨L1, cons true (cons true (cons false (cons true (cons false (cons true (cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))))))))), .A⟩ = some ⟨L2, cons true (cons false (cons true (rep (Y + 2) [true, false] (cons true (R))))), .D⟩) :
    TM.Halts trans ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (cons false (cons false (cons true (cons true (cons false (L)))))))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ :=
  ⟨_, _, steps_seq trans (trio1_f0 (Y := Y) (L := L) (R := R)) (steps_seq trans h1 (steps_seq trans (trio1_f1 (Y := Y) (L := L1) (R := R))
    (steps_seq trans h2 (trio1_f2 (Y := Y) (L := L2) (R := R))))), rfl⟩

/-- Una copia en el borde izquierdo: para, sin hipotesis. -/
theorem trio_borde_para (Y : Nat) (R : Tape) : TM.Halts trans ⟨cons false (cons false (cons true (cons true (cons true (cons true (cons false (cons false (cons true (blank))))))))), cons true (rep (Y + 2) [true, false] (cons true (R))), .A⟩ :=
  ⟨_, _, trio1_borde (Y := Y) (R := R), rfl⟩

end H3006

