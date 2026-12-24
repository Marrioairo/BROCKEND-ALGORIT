import Macro

/-!
# 3006: la forma de la cinta no excluye la parada

MAR (TecNM).  Usa `Machine.lean`, `Gadgets.lean`, `Macro.lean` y la biblioteca `TM` del otro equipo.

`forma_general_para`: el registro E

    <1> S <2> 0 <5> S <6> S <10> S <9> S <4> 1 E>0

(bloques `<n> = (10)^n` mayores que 0, separadores `S = 01100` y un solo defecto `0`) para.  Es de la misma forma que
los registros de la corrida desde cinta vacia.  Por eso "bloques, separadores y un defecto" no sirve, por si sola,
como invariante para demostrar que la maquina no para.  No dice nada sobre la corrida desde cinta vacia.

Todo lo comprueba el nucleo de Lean, sin `native_decide`.
-/

namespace H3006

open TM

theorem para_de_fsteps : ∀ (m : Nat) (c : FCfg St), fsteps m c = none → TM.Halts trans c.toCfg
  | 0, _, h => by cases h
  | m + 1, c, h => by
    simp only [TM.fsteps] at h
    cases e : TM.fstep trans c with
    | none => exact ⟨0, c.toCfg, rfl, by rw [FCfg.step_eq, e]; rfl⟩
    | some c' =>
      rw [e] at h
      obtain ⟨k, d, h₁, h₂⟩ := para_de_fsteps m c' h
      refine ⟨k + 1, d, ?_, h₂⟩
      rw [steps_succ_of_step trans k (by rw [FCfg.step_eq, e]; rfl)]
      exact h₁

/-- `(10)^n` como lista, la celda mas cercana primero. -/
def bl : Nat → List Bool
  | 0 => []
  | n + 1 => false :: true :: bl n

/-- Las celdas a la izquierda de la cabeza, la mas cercana primero. -/
def izq : List Bool :=
  true :: (bl 4 ++ sS ++ bl 9 ++ sS ++ bl 10 ++ sS ++ bl 6 ++ sS ++ bl 5 ++ false :: (bl 2 ++ sS ++ bl 1))

theorem corre_y_para : fsteps 137980 ⟨izq, [], .E⟩ = none := by decide +kernel

/-- El mismo registro, escrito con las definiciones de `Macro.lean` del otro equipo. -/
theorem forma_general_para :
    TM.Halts trans (erec (zone 4 [6, 10, 9] 5 (cons false (blk 2 (app sS (blk 1 blank)))))) :=
  para_de_fsteps _ _ corre_y_para

end H3006
