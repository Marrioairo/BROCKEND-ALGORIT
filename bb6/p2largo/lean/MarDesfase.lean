import MarSitio

/-! Proyecto de MAR (TecNM), con Claude. **Un desfase pegado a la palabra del motor vive como mucho dos llamadas
derechas.** La llamada derecha del motor (en `eng_100`) entra en la region que sigue a la palabra. Si esa region es un
desfase, la llamada vuelve en A y la region queda asi:
- `0 1 1 0` pasa a `1 1 1 0` (es el P2 largo sin digitos delante);
- `1 1 1 0` pasa al bloque alineado `1 0 1 0`;
- `0 0 1 0` pasa al bloque alineado `1 0 1 0`;
- `1 0 1 1 0` seguido de un digito 0 o 1 pasa a dos bloques alineados; seguido de un digito 2, a un bloque, un digito 2 y
  un resto `0`; seguido de un bloque x2, a un bloque, un digito 2 y un resto `1 0` (en ambos casos el desfase se aleja
  dos regiones).
Por eso el unico desfase pegado que puede preceder al alto (`1 1 1 0` en la llamada de la fase c) es `0 1 1 0`, y
tiene que haber nacido en el ciclo anterior. -/

namespace H122751

open TM

theorem rs_0110 (R : Tape) : RCall (cons false (wt1 R)) .C (cons true (wt1 R)) .A := by
  intro L; exact ⟨1, rfl⟩

theorem rs_1110 (R : Tape) : RCall (cons true (wt1 R)) .C (wx R) .A := by
  intro L; exact ⟨5, rfl⟩

theorem rs_0010 (R : Tape) : RCall (cons false (wt0 R)) .C (wx R) .A := by
  intro L; exact ⟨1, rfl⟩

theorem rs_10110_1 (R : Tape) : RCall (cons true (cons false (wt1 (wt1 R)))) .C (wx (wx R)) .A := by
  intro L; exact ⟨23, rfl⟩

/-- Con un digito 2 detras queda un bloque, un digito 2 y un resto `0`: un desfase nuevo, dos regiones mas lejos. -/
theorem rs_10110_2 (R : Tape) : RCall (cons true (cons false (wt1 (wt2 R)))) .C (wx (wt2 (cons false R))) .A := by
  intro L; exact ⟨23, rfl⟩

/-- Con un bloque x2 detras queda un bloque, un digito 2 y un resto `1 0` (el desfase se aleja dos regiones). -/
theorem rs_10110_x (R : Tape) : RCall (cons true (cons false (wt1 (wx R)))) .C (wx (wt2 (cons true (cons false R)))) .A := by
  intro L; exact ⟨23, rfl⟩

/-- Con un digito 0 detras, la llamada pasa al contador que sigue (que responde por `RQ`) y vuelve: dos bloques. -/
theorem rs_10110_0 (R R' : Tape) (h : RQ R R') : RCall (cons true (cons false (wt1 (wt0 R)))) .C (wx (wx R')) .A := by
  intro L
  have h1 : steps 8 ⟨L, cons true (cons false (wt1 (wt0 R))), .C⟩ =
      some ⟨cons true (cons false (cons true (cons true (cons true (cons false (cons false (cons false L))))))), R, .C⟩ := rfl
  rcases h with a | a
  · obtain ⟨n, c⟩ := a (cons true (cons false (cons true (cons true (cons true (cons false (cons false (cons false L))))))))
    have h2 : steps 22 ⟨cons false (cons true (cons true (cons true (cons false (cons false (cons false L)))))), cons true R', .A⟩ =
        some ⟨tail L, cons (L 0) (wx (wx R')), .A⟩ := rfl
    exact ⟨_, sx (sx h1 c) h2⟩
  · obtain ⟨n, c⟩ := a (cons true (cons false (cons true (cons true (cons true (cons false (cons false (cons false L))))))))
    have h2 : steps 22 ⟨cons false (cons true (cons true (cons true (cons false (cons false (cons false L)))))), cons true R', .D⟩ =
        some ⟨tail L, cons (L 0) (wx (wx R')), .A⟩ := rfl
    exact ⟨_, sx (sx h1 c) h2⟩

/-- Los cuatro desfases pegados responden a la llamada del motor (protocolo `RQ`). -/
theorem rq_0110 (R : Tape) : RQ (cons false (wt1 R)) (cons true (wt1 R)) := Or.inl (rs_0110 R)
theorem rq_1110 (R : Tape) : RQ (cons true (wt1 R)) (wx R) := Or.inl (rs_1110 R)
theorem rq_0010 (R : Tape) : RQ (cons false (wt0 R)) (wx R) := Or.inl (rs_0010 R)

end H122751

#print axioms H122751.rs_0110
#print axioms H122751.rs_1110
#print axioms H122751.rs_0010
#print axioms H122751.rs_10110_1
#print axioms H122751.rs_10110_2
#print axioms H122751.rs_10110_x
#print axioms H122751.rs_10110_0
