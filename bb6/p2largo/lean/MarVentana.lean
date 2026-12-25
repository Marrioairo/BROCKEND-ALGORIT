import Room

/-! Proyecto de MAR (TecNM), con Claude. Generado por gen_ventana.py.
Que hace la ventana de un P2 largo cuando la cadena de la izquierda desborda en la llamada 1, 2 o 3.
Usa definiciones y lemas de fractal-geometry-explorer/busy-beaver-explorer (commit 050be45). -/

namespace H122751

open TM

/-- Estados con que la cabeza puede volver a la ventana sin peligro. -/
def Fin (l : Tape) (s : St) : Prop := s = .A ∨ s = .D ∨ (s = .C ∧ l 0 = true ∧ l 1 = false)

theorem win_0_F (L L1 X X2 R : Tape) (hp : Pn Q0 0 L L1) (h : Brk .F L1 X) (hq : Pn Q2 0 X X2) :
    ∃ n l' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ = some ⟨l', cons true (cons true (cons true R)), s⟩ ∧
      Fin l' s := by
  have e0 : L = L1 := hp
  subst e0
  have ez : X = X2 := hq
  subst ez
  have h1 : steps 7 ⟨cons true (cons false (cons true (cons true (L)))), cons false (cons true (cons true (R))), .C⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
  obtain ⟨n3, c2⟩ := h.1 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h4 : steps 1 ⟨L, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
  obtain ⟨n6, c5⟩ := h.2 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h7 : steps 4 ⟨X, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .F⟩ = some ⟨cons true (cons false (cons true (cons true (X)))), cons true (cons true (cons true (R))), .C⟩ := rfl
  refine ⟨_, _, _, ?_, sx (sx (sx (sx (h1) c2) h4) c5) h7, by simp [Fin, TM.cons]⟩; omega

theorem win_0_C (L L1 X X2 R : Tape) (hp : Pn Q0 0 L L1) (h : Brk .C L1 X) (hq : Pn Q2 1 X X2) :
    ∃ n l' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ = some ⟨l', cons true (cons true (cons true R)), s⟩ ∧
      Fin l' s := by
  have e0 : L = L1 := hp
  subst e0
  obtain ⟨N1, f1, ez⟩ := hq
  have ez' : N1 = X2 := ez
  subst ez'
  have h8 : steps 7 ⟨cons true (cons false (cons true (cons true (L)))), cons false (cons true (cons true (R))), .C⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
  obtain ⟨n10, c9⟩ := h.1 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h11 : steps 1 ⟨L, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
  obtain ⟨n13, c12⟩ := h.2 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h14 : steps 1 ⟨X, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail X, cons (X 0) (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
  obtain ⟨n16, c15⟩ := f1.1 (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h17 : steps 4 ⟨N1, cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons true (cons false (cons false (cons false (N1)))), cons true (cons true (cons true (R))), .C⟩ := rfl
  refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (h8) c9) h11) c12) h14) c15) h17, by simp [Fin, TM.cons]⟩; omega

theorem win_1_D (L L1 X X2 R : Tape) (hp : Pn Q0 1 L L1) (h : Brk .D L1 X) (hq : Pn Q2 0 X X2) :
    ∃ n l' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ = some ⟨l', cons true (cons true (cons true R)), s⟩ ∧
      Fin l' s := by
  have e1 := pn1 hp
  have ez : X = X2 := hq
  subst ez
  have h18 : steps 7 ⟨cons true (cons false (cons true (cons true (L)))), cons false (cons true (cons true (R))), .C⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
  obtain ⟨n20, c19⟩ := e1.1 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h21 : steps 1 ⟨L, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
  rcases e1.2 with a22 | ⟨Lm22, a22, b22⟩
  · skip
    obtain ⟨n24, c23⟩ := a22 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h25 : steps 3 ⟨L1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n27, c26⟩ := h.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h28 : steps 1 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n30, c29⟩ := h.2 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h31 : steps 4 ⟨X, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .D⟩ = some ⟨cons true (cons true (cons false (cons false (X)))), cons true (cons true (cons true (R))), .A⟩ := rfl
    refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (h18) c19) h21) c23) h25) c26) h28) c29) h31, by simp [Fin, TM.cons]⟩; omega
  · skip
    obtain ⟨n33, c32⟩ := a22 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h34 : steps 1 ⟨Lm22, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm22, cons (Lm22 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n36, c35⟩ := b22 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h37 : steps 3 ⟨L1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n39, c38⟩ := h.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h40 : steps 1 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n42, c41⟩ := h.2 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h43 : steps 4 ⟨X, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .D⟩ = some ⟨cons true (cons true (cons false (cons false (X)))), cons true (cons true (cons true (R))), .A⟩ := rfl
    refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h18) c19) h21) c32) h34) c35) h37) c38) h40) c41) h43, by simp [Fin, TM.cons]⟩; omega

theorem win_1_F (L L1 X X2 R : Tape) (hp : Pn Q0 1 L L1) (h : Brk .F L1 X) (hq : Pn Q2 2 X X2) :
    ∃ n l' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ = some ⟨l', cons true (cons true (cons true R)), s⟩ ∧
      Fin l' s := by
  have e1 := pn1 hp
  obtain ⟨N1, f1, N2, f2, ez⟩ := hq
  have ez' : N2 = X2 := ez
  subst ez'
  have h44 : steps 7 ⟨cons true (cons false (cons true (cons true (L)))), cons false (cons true (cons true (R))), .C⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
  obtain ⟨n46, c45⟩ := e1.1 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h47 : steps 1 ⟨L, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
  rcases e1.2 with a48 | ⟨Lm48, a48, b48⟩
  · skip
    obtain ⟨n50, c49⟩ := a48 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h51 : steps 3 ⟨L1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n53, c52⟩ := h.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h54 : steps 1 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n56, c55⟩ := h.2 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h57 : steps 3 ⟨X, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .F⟩ = some ⟨tail X, cons (X 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n59, c58⟩ := f1.2 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h60 : steps 1 ⟨N1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
    obtain ⟨n62, c61⟩ := f2.1 (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h63 : steps 4 ⟨N2, cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons true (cons false (cons false (cons false (N2)))), cons true (cons true (cons true (R))), .C⟩ := rfl
    refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h44) c45) h47) c49) h51) c52) h54) c55) h57) c58) h60) c61) h63, by simp [Fin, TM.cons]⟩; omega
  · skip
    obtain ⟨n65, c64⟩ := a48 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h66 : steps 1 ⟨Lm48, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm48, cons (Lm48 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n68, c67⟩ := b48 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h69 : steps 3 ⟨L1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n71, c70⟩ := h.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h72 : steps 1 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n74, c73⟩ := h.2 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h75 : steps 3 ⟨X, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .F⟩ = some ⟨tail X, cons (X 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n77, c76⟩ := f1.2 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h78 : steps 1 ⟨N1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
    obtain ⟨n80, c79⟩ := f2.1 (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h81 : steps 4 ⟨N2, cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons true (cons false (cons false (cons false (N2)))), cons true (cons true (cons true (R))), .C⟩ := rfl
    refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h44) c45) h47) c64) h66) c67) h69) c70) h72) c73) h75) c76) h78) c79) h81, by simp [Fin, TM.cons]⟩; omega

theorem win_1_C (L L1 X X2 R : Tape) (hp : Pn Q0 1 L L1) (h : Brk .C L1 X) (hq : Pn Q2 2 X X2) :
    ∃ n l' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ = some ⟨l', cons true (cons true (cons true R)), s⟩ ∧
      Fin l' s := by
  have e1 := pn1 hp
  obtain ⟨N1, f1, N2, f2, ez⟩ := hq
  have ez' : N2 = X2 := ez
  subst ez'
  have h82 : steps 7 ⟨cons true (cons false (cons true (cons true (L)))), cons false (cons true (cons true (R))), .C⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
  obtain ⟨n84, c83⟩ := e1.1 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h85 : steps 1 ⟨L, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
  rcases e1.2 with a86 | ⟨Lm86, a86, b86⟩
  · skip
    obtain ⟨n88, c87⟩ := a86 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h89 : steps 3 ⟨L1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n91, c90⟩ := h.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h92 : steps 1 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n94, c93⟩ := h.2 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h95 : steps 1 ⟨X, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail X, cons (X 0) (cons true (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
    obtain ⟨n97, c96⟩ := f1.1 (cons true (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h98 : steps 5 ⟨N1, cons true (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
    obtain ⟨n100, c99⟩ := f2.1 (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h101 : steps 4 ⟨N2, cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons true (cons false (cons false (cons false (N2)))), cons true (cons true (cons true (R))), .C⟩ := rfl
    refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h82) c83) h85) c87) h89) c90) h92) c93) h95) c96) h98) c99) h101, by simp [Fin, TM.cons]⟩; omega
  · skip
    obtain ⟨n103, c102⟩ := a86 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h104 : steps 1 ⟨Lm86, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm86, cons (Lm86 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n106, c105⟩ := b86 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h107 : steps 3 ⟨L1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n109, c108⟩ := h.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h110 : steps 1 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n112, c111⟩ := h.2 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h113 : steps 1 ⟨X, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail X, cons (X 0) (cons true (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
    obtain ⟨n115, c114⟩ := f1.1 (cons true (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h116 : steps 5 ⟨N1, cons true (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
    obtain ⟨n118, c117⟩ := f2.1 (cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h119 : steps 4 ⟨N2, cons true (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons true (cons false (cons false (cons false (N2)))), cons true (cons true (cons true (R))), .C⟩ := rfl
    refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h82) c83) h85) c102) h104) c105) h107) c108) h110) c111) h113) c114) h116) c117) h119, by simp [Fin, TM.cons]⟩; omega

theorem win_2_D (L L1 X X2 R : Tape) (hp : Pn Q0 2 L L1) (h : Brk .D L1 X) (hq : Pn Q2 0 X X2) :
    ∃ n l' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ = some ⟨l', cons true (cons true (cons true R)), s⟩ ∧
      Fin l' s := by
  obtain ⟨M1, e1, e2⟩ := pn2 hp
  have ez : X = X2 := hq
  subst ez
  have h120 : steps 7 ⟨cons true (cons false (cons true (cons true (L)))), cons false (cons true (cons true (R))), .C⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
  obtain ⟨n122, c121⟩ := e1.1 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h123 : steps 1 ⟨L, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
  rcases e1.2 with a124 | ⟨Lm124, a124, b124⟩
  · skip
    obtain ⟨n126, c125⟩ := a124 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h127 : steps 3 ⟨M1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n129, c128⟩ := e2.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h130 : steps 1 ⟨M1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    rcases e2.2 with a131 | ⟨Lm131, a131, b131⟩
    · skip
      obtain ⟨n133, c132⟩ := a131 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h134 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n136, c135⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h137 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n139, c138⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h140 : steps 12 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .D⟩ = some ⟨cons false (cons true (cons false (cons true (X)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h120) c121) h123) c125) h127) c128) h130) c132) h134) c135) h137) c138) h140, by simp [Fin, TM.cons]⟩; omega
    · skip
      obtain ⟨n142, c141⟩ := a131 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h143 : steps 1 ⟨Lm131, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm131, cons (Lm131 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n145, c144⟩ := b131 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h146 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n148, c147⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h149 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n151, c150⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h152 : steps 12 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .D⟩ = some ⟨cons false (cons true (cons false (cons true (X)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h120) c121) h123) c125) h127) c128) h130) c141) h143) c144) h146) c147) h149) c150) h152, by simp [Fin, TM.cons]⟩; omega
  · skip
    obtain ⟨n154, c153⟩ := a124 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h155 : steps 1 ⟨Lm124, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm124, cons (Lm124 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n157, c156⟩ := b124 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h158 : steps 3 ⟨M1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n160, c159⟩ := e2.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h161 : steps 1 ⟨M1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    rcases e2.2 with a162 | ⟨Lm162, a162, b162⟩
    · skip
      obtain ⟨n164, c163⟩ := a162 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h165 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n167, c166⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h168 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n170, c169⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h171 : steps 12 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .D⟩ = some ⟨cons false (cons true (cons false (cons true (X)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h120) c121) h123) c153) h155) c156) h158) c159) h161) c163) h165) c166) h168) c169) h171, by simp [Fin, TM.cons]⟩; omega
    · skip
      obtain ⟨n173, c172⟩ := a162 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h174 : steps 1 ⟨Lm162, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm162, cons (Lm162 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n176, c175⟩ := b162 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h177 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n179, c178⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h180 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n182, c181⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h183 : steps 12 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .D⟩ = some ⟨cons false (cons true (cons false (cons true (X)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h120) c121) h123) c153) h155) c156) h158) c159) h161) c172) h174) c175) h177) c178) h180) c181) h183, by simp [Fin, TM.cons]⟩; omega

theorem win_2_F (L L1 X X2 R : Tape) (hp : Pn Q0 2 L L1) (h : Brk .F L1 X) (hq : Pn Q2 5 X X2) :
    ∃ n l' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ = some ⟨l', cons true (cons true (cons true R)), s⟩ ∧
      Fin l' s := by
  obtain ⟨M1, e1, e2⟩ := pn2 hp
  obtain ⟨N1, f1, N2, f2, N3, f3, N4, f4, N5, f5, ez⟩ := hq
  have ez' : N5 = X2 := ez
  subst ez'
  have h184 : steps 7 ⟨cons true (cons false (cons true (cons true (L)))), cons false (cons true (cons true (R))), .C⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
  obtain ⟨n186, c185⟩ := e1.1 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h187 : steps 1 ⟨L, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
  rcases e1.2 with a188 | ⟨Lm188, a188, b188⟩
  · skip
    obtain ⟨n190, c189⟩ := a188 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h191 : steps 3 ⟨M1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n193, c192⟩ := e2.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h194 : steps 1 ⟨M1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    rcases e2.2 with a195 | ⟨Lm195, a195, b195⟩
    · skip
      obtain ⟨n197, c196⟩ := a195 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h198 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n200, c199⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h201 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n203, c202⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h204 : steps 3 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .F⟩ = some ⟨tail X, cons (X 0) (cons false (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n206, c205⟩ := f1.2 (cons false (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h207 : steps 1 ⟨N1, cons false (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n209, c208⟩ := f2.1 (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h210 : steps 13 ⟨N2, cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N2, cons (N2 0) (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n212, c211⟩ := f3.2 (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h213 : steps 1 ⟨N3, cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N3, cons (N3 0) (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n215, c214⟩ := f4.1 (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h216 : steps 5 ⟨N4, cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N4, cons (N4 0) (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n218, c217⟩ := f5.1 (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h219 : steps 8 ⟨N5, cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons false (cons true (cons false (cons true (N5)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h184) c185) h187) c189) h191) c192) h194) c196) h198) c199) h201) c202) h204) c205) h207) c208) h210) c211) h213) c214) h216) c217) h219, by simp [Fin, TM.cons]⟩; omega
    · skip
      obtain ⟨n221, c220⟩ := a195 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h222 : steps 1 ⟨Lm195, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm195, cons (Lm195 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n224, c223⟩ := b195 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h225 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n227, c226⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h228 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n230, c229⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h231 : steps 3 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .F⟩ = some ⟨tail X, cons (X 0) (cons false (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n233, c232⟩ := f1.2 (cons false (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h234 : steps 1 ⟨N1, cons false (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n236, c235⟩ := f2.1 (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h237 : steps 13 ⟨N2, cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N2, cons (N2 0) (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n239, c238⟩ := f3.2 (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h240 : steps 1 ⟨N3, cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N3, cons (N3 0) (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n242, c241⟩ := f4.1 (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h243 : steps 5 ⟨N4, cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N4, cons (N4 0) (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n245, c244⟩ := f5.1 (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h246 : steps 8 ⟨N5, cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons false (cons true (cons false (cons true (N5)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h184) c185) h187) c189) h191) c192) h194) c220) h222) c223) h225) c226) h228) c229) h231) c232) h234) c235) h237) c238) h240) c241) h243) c244) h246, by simp [Fin, TM.cons]⟩; omega
  · skip
    obtain ⟨n248, c247⟩ := a188 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h249 : steps 1 ⟨Lm188, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm188, cons (Lm188 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n251, c250⟩ := b188 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h252 : steps 3 ⟨M1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n254, c253⟩ := e2.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h255 : steps 1 ⟨M1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    rcases e2.2 with a256 | ⟨Lm256, a256, b256⟩
    · skip
      obtain ⟨n258, c257⟩ := a256 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h259 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n261, c260⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h262 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n264, c263⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h265 : steps 3 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .F⟩ = some ⟨tail X, cons (X 0) (cons false (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n267, c266⟩ := f1.2 (cons false (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h268 : steps 1 ⟨N1, cons false (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n270, c269⟩ := f2.1 (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h271 : steps 13 ⟨N2, cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N2, cons (N2 0) (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n273, c272⟩ := f3.2 (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h274 : steps 1 ⟨N3, cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N3, cons (N3 0) (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n276, c275⟩ := f4.1 (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h277 : steps 5 ⟨N4, cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N4, cons (N4 0) (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n279, c278⟩ := f5.1 (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h280 : steps 8 ⟨N5, cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons false (cons true (cons false (cons true (N5)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h184) c185) h187) c247) h249) c250) h252) c253) h255) c257) h259) c260) h262) c263) h265) c266) h268) c269) h271) c272) h274) c275) h277) c278) h280, by simp [Fin, TM.cons]⟩; omega
    · skip
      obtain ⟨n282, c281⟩ := a256 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h283 : steps 1 ⟨Lm256, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm256, cons (Lm256 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n285, c284⟩ := b256 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h286 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n288, c287⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h289 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n291, c290⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h292 : steps 3 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .F⟩ = some ⟨tail X, cons (X 0) (cons false (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n294, c293⟩ := f1.2 (cons false (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h295 : steps 1 ⟨N1, cons false (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n297, c296⟩ := f2.1 (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h298 : steps 13 ⟨N2, cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N2, cons (N2 0) (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n300, c299⟩ := f3.2 (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h301 : steps 1 ⟨N3, cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N3, cons (N3 0) (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n303, c302⟩ := f4.1 (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h304 : steps 5 ⟨N4, cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N4, cons (N4 0) (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n306, c305⟩ := f5.1 (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h307 : steps 8 ⟨N5, cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons false (cons true (cons false (cons true (N5)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h184) c185) h187) c247) h249) c250) h252) c253) h255) c281) h283) c284) h286) c287) h289) c290) h292) c293) h295) c296) h298) c299) h301) c302) h304) c305) h307, by simp [Fin, TM.cons]⟩; omega

theorem win_2_C (L L1 X X2 R : Tape) (hp : Pn Q0 2 L L1) (h : Brk .C L1 X) (hq : Pn Q2 5 X X2) :
    ∃ n l' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ = some ⟨l', cons true (cons true (cons true R)), s⟩ ∧
      Fin l' s := by
  obtain ⟨M1, e1, e2⟩ := pn2 hp
  obtain ⟨N1, f1, N2, f2, N3, f3, N4, f4, N5, f5, ez⟩ := hq
  have ez' : N5 = X2 := ez
  subst ez'
  have h308 : steps 7 ⟨cons true (cons false (cons true (cons true (L)))), cons false (cons true (cons true (R))), .C⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
  obtain ⟨n310, c309⟩ := e1.1 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
  have h311 : steps 1 ⟨L, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L, cons (L 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
  rcases e1.2 with a312 | ⟨Lm312, a312, b312⟩
  · skip
    obtain ⟨n314, c313⟩ := a312 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h315 : steps 3 ⟨M1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n317, c316⟩ := e2.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h318 : steps 1 ⟨M1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    rcases e2.2 with a319 | ⟨Lm319, a319, b319⟩
    · skip
      obtain ⟨n321, c320⟩ := a319 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h322 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n324, c323⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h325 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n327, c326⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h328 : steps 1 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail X, cons (X 0) (cons true (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n330, c329⟩ := f1.1 (cons true (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h331 : steps 5 ⟨N1, cons true (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n333, c332⟩ := f2.1 (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h334 : steps 13 ⟨N2, cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N2, cons (N2 0) (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n336, c335⟩ := f3.2 (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h337 : steps 1 ⟨N3, cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N3, cons (N3 0) (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n339, c338⟩ := f4.1 (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h340 : steps 5 ⟨N4, cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N4, cons (N4 0) (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n342, c341⟩ := f5.1 (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h343 : steps 8 ⟨N5, cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons false (cons true (cons false (cons true (N5)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h308) c309) h311) c313) h315) c316) h318) c320) h322) c323) h325) c326) h328) c329) h331) c332) h334) c335) h337) c338) h340) c341) h343, by simp [Fin, TM.cons]⟩; omega
    · skip
      obtain ⟨n345, c344⟩ := a319 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h346 : steps 1 ⟨Lm319, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm319, cons (Lm319 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n348, c347⟩ := b319 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h349 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n351, c350⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h352 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n354, c353⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h355 : steps 1 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail X, cons (X 0) (cons true (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n357, c356⟩ := f1.1 (cons true (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h358 : steps 5 ⟨N1, cons true (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n360, c359⟩ := f2.1 (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h361 : steps 13 ⟨N2, cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N2, cons (N2 0) (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n363, c362⟩ := f3.2 (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h364 : steps 1 ⟨N3, cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N3, cons (N3 0) (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n366, c365⟩ := f4.1 (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h367 : steps 5 ⟨N4, cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N4, cons (N4 0) (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n369, c368⟩ := f5.1 (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h370 : steps 8 ⟨N5, cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons false (cons true (cons false (cons true (N5)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h308) c309) h311) c313) h315) c316) h318) c344) h346) c347) h349) c350) h352) c353) h355) c356) h358) c359) h361) c362) h364) c365) h367) c368) h370, by simp [Fin, TM.cons]⟩; omega
  · skip
    obtain ⟨n372, c371⟩ := a312 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h373 : steps 1 ⟨Lm312, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm312, cons (Lm312 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    obtain ⟨n375, c374⟩ := b312 (cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h376 : steps 3 ⟨M1, cons false (cons false (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
    obtain ⟨n378, c377⟩ := e2.1 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
    have h379 : steps 1 ⟨M1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail M1, cons (M1 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
    rcases e2.2 with a380 | ⟨Lm380, a380, b380⟩
    · skip
      obtain ⟨n382, c381⟩ := a380 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h383 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n385, c384⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h386 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n388, c387⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h389 : steps 1 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail X, cons (X 0) (cons true (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n391, c390⟩ := f1.1 (cons true (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h392 : steps 5 ⟨N1, cons true (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n394, c393⟩ := f2.1 (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h395 : steps 13 ⟨N2, cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N2, cons (N2 0) (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n397, c396⟩ := f3.2 (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h398 : steps 1 ⟨N3, cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N3, cons (N3 0) (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n400, c399⟩ := f4.1 (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h401 : steps 5 ⟨N4, cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N4, cons (N4 0) (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n403, c402⟩ := f5.1 (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h404 : steps 8 ⟨N5, cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons false (cons true (cons false (cons true (N5)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h308) c309) h311) c371) h373) c374) h376) c377) h379) c381) h383) c384) h386) c387) h389) c390) h392) c393) h395) c396) h398) c399) h401) c402) h404, by simp [Fin, TM.cons]⟩; omega
    · skip
      obtain ⟨n406, c405⟩ := a380 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h407 : steps 1 ⟨Lm380, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail Lm380, cons (Lm380 0) (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n409, c408⟩ := b380 (cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))))
      have h410 : steps 7 ⟨L1, cons false (cons true (cons true (cons false (cons true (cons true (cons true (R))))))), .E⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n412, c411⟩ := h.1 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h413 : steps 1 ⟨L1, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .B⟩ = some ⟨tail L1, cons (L1 0) (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .C⟩ := rfl
      obtain ⟨n415, c414⟩ := h.2 (cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h416 : steps 1 ⟨X, cons false (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail X, cons (X 0) (cons true (cons true (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n418, c417⟩ := f1.1 (cons true (cons true (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h419 : steps 5 ⟨N1, cons true (cons true (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N1, cons (N1 0) (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n421, c420⟩ := f2.1 (cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))))
      have h422 : steps 13 ⟨N2, cons true (cons false (cons false (cons false (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N2, cons (N2 0) (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .D⟩ := rfl
      obtain ⟨n424, c423⟩ := f3.2 (cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h425 : steps 1 ⟨N3, cons false (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N3, cons (N3 0) (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n427, c426⟩ := f4.1 (cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h428 : steps 5 ⟨N4, cons true (cons true (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨tail N4, cons (N4 0) (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R)))))))), .A⟩ := rfl
      obtain ⟨n430, c429⟩ := f5.1 (cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))))
      have h431 : steps 8 ⟨N5, cons true (cons false (cons false (cons true (cons true (cons true (cons true (R))))))), .C⟩ = some ⟨cons false (cons true (cons false (cons true (N5)))), cons true (cons true (cons true (R))), .D⟩ := rfl
      refine ⟨_, _, _, ?_, sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (sx (h308) c309) h311) c371) h373) c374) h376) c377) h379) c405) h407) c408) h410) c411) h413) c414) h416) c417) h419) c420) h422) c423) h425) c426) h428) c429) h431, by simp [Fin, TM.cons]⟩; omega

end H122751
