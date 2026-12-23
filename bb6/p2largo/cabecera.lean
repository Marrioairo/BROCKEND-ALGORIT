import Room

/-! Proyecto de MAR (TecNM), con Claude. Generado por gen_ventana.py.
Que hace la ventana de un P2 largo cuando la cadena de la izquierda desborda en la llamada 1, 2 o 3.
Usa definiciones y lemas de fractal-geometry-explorer/busy-beaver-explorer (commit 050be45). -/

namespace H122751

open TM

/-- Estados con que la cabeza puede volver a la ventana sin peligro. -/
def Fin (l : Tape) (s : St) : Prop := s = .A ∨ s = .D ∨ (s = .C ∧ l 0 = true ∧ l 1 = false)

