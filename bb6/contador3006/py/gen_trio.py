"""Genera lean/Trio.lean: la pieza (A) de la 3006, el trio de unos junto al defecto activo.

MAR (TecNM).  Usa bbtools.symtm (del otro equipo, solo lectura) para escribir cada fase como un lema de Lean con
contextos L y R arbitrarios, y junta las fases en teoremas.

uso: python3 -I bb6/contador3006/py/gen_trio.py /ruta/a/busy-beaver-explorer-extraido  > Trio.lean
     (la carpeta debe tener tools/py/bbtools, como la que extrae verificar.sh)

Notacion de celdas: `<n>` = (10)^n.  La senal llega al defecto activo `0` con `A> 1 (10)^(Y+2) 1 R`
(la forma de `to_turn` de Macro.lean).  La ventana es `V 0 1 1 1 1 0 0 A>`: cuatro unos seguidos a la izquierda.
"""
import sys
import os

sys.path.insert(0, os.path.join(sys.argv[1], 'tools/py'))
from bbtools import symtm  # noqa: E402

M = '1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---'
TRIO = '0 1 1 1 1 0 0'          # el 0 aislado, los cuatro unos, el 0 del bloque <1> y el defecto activo 0
LLEGA = 'A> 1 (10)^Y+2 1 R'


def P(s):
    return symtm.Config.parse(s)


def lema(nombre, ini, fin, doc):
    txt, f = symtm.prove(M, nombre, ini, fin, doc=doc, max_seg=20)
    return txt, f


def rt(tks):
    return symtm.right_term(tks)


out = []
hechos = {}

# ---------------------------------------------------------------- dos copias o mas: L <k+2> 0 1 1 1 1 0 [0]
fases_dos = [
    ('trio2_f0', f'L (10)^k+2 {TRIO} {LLEGA}', 'L A> 1 (10)^k+2 1 0 1 0 1 0 0 (10)^Y+2 1 R',
     'Dos copias o mas: la senal llega al trio y sale a L en forma estandar; el trio ya no esta.'),
    ('trio2_f1', 'L D> 0 1 0 1 0 0 (10)^Y+2 1 R', 'L A> 1 1 0 1 0 1 (10)^Y+2 1 R',
     'Dos copias o mas: D vuelve (L se quedo con `1 (10)^(k+2) 1`) y manda otra senal estandar a L.'),
    ('trio2_f2', 'L D> (10)^Y+2 1 R', 'L 0 1 1 0 0 (10)^Y D> R',
     'Dos copias o mas: D vuelve (L se quedo con `1 (10)^2 1`) y sale por la derecha, como en `dunit`.'),
]
# ---------------------------------------------------------------- una copia detras de S: L S <1> 0 1 1 1 1 0 [0]
fases_una = [
    ('trio1_f0', f'L 0 1 1 0 0 1 0 {TRIO} {LLEGA}', 'L A> 1 1 0 1 0 1 1 0 1 0 1 0 1 0 0 (10)^Y+2 1 R',
     'Una copia detras de S: la senal sale a L en forma estandar.'),
    ('trio1_f1', 'L D> 1 0 1 0 1 0 1 0 0 (10)^Y+2 1 R', 'L A> 1 1 0 1 0 1 1 0 1 (10)^Y+2 1 R',
     'Una copia detras de S: D vuelve (L se quedo con `1 (10)^2 1`) y manda otra senal estandar a L.'),
    ('trio1_f2', 'L D> 1 0 1 (10)^Y+2 1 R', 'L 0 1 1 F> 1 0 (10)^Y+1 1 R',
     'Una copia detras de S: D vuelve otra vez y la maquina llega a F leyendo 1 (para).'),
]
# ---------------------------------------------------------------- sin hipotesis sobre L
solos = [
    ('trio1_borde', f'0^inf 1 0 {TRIO} {LLEGA}', '0^inf 1 0 1 0 0 1 1 0 0 1 0 1 0 0 1 1 F> 1 0 (10)^Y+1 1 R',
     'Una copia en el borde izquierdo de la cinta: para, para todo Y y R.'),
    ('trio1_tras0', f'L (10)^j+2 0 1 0 {TRIO} {LLEGA}',
     'L (10)^j 0 1 0 1 0 1 0 1 0 1 0 1 0 1 0 0 1 1 0 (01)^Y 0 D> R',
     'Una copia detras de un defecto `0` con bloque j+2 delante: D sale por la derecha (no para).'),
    ('trio1_tras1', f'L (10)^j+2 1 1 0 {TRIO} {LLEGA}',
     'L (10)^j 1 1 0 1 0 1 0 1 0 1 0 1 0 1 0 0 1 1 0 (01)^Y 0 D> R',
     'Una copia detras de un defecto `1` con bloque j+2 delante: D sale por la derecha (no para).'),
]

for grupo in (fases_dos, fases_una, solos):
    for nombre, ini, fin, doc in grupo:
        txt, f = lema(nombre, ini, fin, doc)
        out.append(txt)
        hechos[nombre] = (P(ini), f)
        print(nombre, f.steps, file=sys.stderr)


def junta(nombre, fases, absorbe, final, doc):
    """Teorema que encadena fase0, h1 (L devuelve), fase1, h2 (L1 devuelve), fase2."""
    (i0, f0), (i1, f1), (i2, f2) = (hechos[x] for x in fases)
    vs = sorted(i0.vars() | i1.vars() | i2.vars())
    # h1: desde el final de la fase 0 (con L) hasta el inicio de la fase 1 (con L1)
    h1 = f"(h1 : steps n1 ⟨L, {rt(f0.right)}, .A⟩ = some ⟨L1, {rt(i1.right)}, .D⟩)"
    h2 = f"(h2 : steps n2 ⟨L1, {rt(f1.right)}, .A⟩ = some ⟨L2, {rt(i2.right)}, .D⟩)"
    tot = f"({f0.steps.lean()}) + n1 + ({f1.steps.lean()}) + n2 + ({f2.steps.lean()})"
    ini = symtm.cfg_term(i0)
    a = f"{fases[0]} " + ' '.join(f'({v} := {v})' for v in sorted(i0.vars())) + " (L := L) (R := R)"
    b = f"{fases[1]} " + ' '.join(f'({v} := {v})' for v in sorted(i1.vars())) + " (L := L1) (R := R)"
    c = f"{fases[2]} " + ' '.join(f'({v} := {v})' for v in sorted(i2.vars())) + " (L := L2) (R := R)"
    f2t = symtm.cfg_term(f2).replace('⟨L,', '⟨L2,').replace('(L)', '(L2)')
    lines = [f"/-- {doc} -/",
             f"theorem {nombre} ({' '.join(vs)} : Nat) (L R L1 L2 : Tape) (n1 n2 : Nat)",
             f"    {h1}",
             f"    {h2} :"]
    if final == 'sale':
        lines += [f"    steps ({tot}) {ini} = some {f2t} := by",
                  f"  have a := {a}", f"  have b := {b}", f"  have c := {c}",
                  "  exact steps_congr trans (by omega)",
                  "    (steps_seq trans a (steps_seq trans h1 (steps_seq trans b (steps_seq trans h2 c))))"]
    else:
        lines += [f"    TM.Halts trans {ini} :=",
                  f"  ⟨_, _, steps_seq trans ({a}) (steps_seq trans h1 (steps_seq trans ({b})",
                  f"    (steps_seq trans h2 ({c})))), rfl⟩"]
    return '\n'.join(lines) + '\n'


out.append(junta('trio_dos_copias', ['trio2_f0', 'trio2_f1', 'trio2_f2'], None, 'sale',
                 'La pieza (A): con dos copias o mas (`<k+2>`) delante del `0` aislado, si L devuelve las dos senales '
                 'estandar que recibe (h1, h2), D sale por la derecha y el trio no para la maquina.'))
out.append(junta('trio_una_copia', ['trio1_f0', 'trio1_f1', 'trio1_f2'], None, 'para',
                 'El contraste: con una sola copia detras de `S`, si L devuelve las dos senales, la maquina para.'))
i, f = hechos['trio1_borde']
out.append("/-- Una copia en el borde izquierdo: para, sin hipotesis. -/\n"
           f"theorem trio_borde_para (Y : Nat) (R : Tape) : TM.Halts trans {symtm.cfg_term(i)} :=\n"
           "  ⟨_, _, trio1_borde (Y := Y) (R := R), rfl⟩\n")

cab = ("import Macro\n\n/-!\n# 3006: el trio de unos junto al defecto activo (pieza A)\n\n"
       "MAR (TecNM).  Escrito por `py/gen_trio.py` con `bbtools.symtm.prove` (del otro equipo); no editar a mano.\n"
       "Usa `Machine.lean` y la biblioteca `TM` del otro equipo.\n\n"
       "La senal llega al defecto activo `0` con cuatro unos a su izquierda: `V 0 1 1 1 1 0 0 A> 1 (10)^(Y+2) 1 R`.\n"
       "* `trio_dos_copias`: `V = L <k+2>`; si L devuelve las dos senales estandar, D sale por la derecha.\n"
       "* `trio_una_copia`: `V = L S <1>`; si L devuelve las dos senales, la maquina para.\n"
       "* `trio_borde_para`: `V = 0^inf <1>`: para.  `trio1_tras0`, `trio1_tras1`: `V = L <j+2> 0 <1>` o\n"
       "  `L <j+2> 1 <1>`: D sale por la derecha.\n"
       "Las hipotesis h1, h2 dicen que L, al recibir la senal `A> 1 (10)^P 1 W`, la devuelve como `D> W`: es lo que\n"
       "hacen `turn0'`, `turn1'` y `dpass` con `dunit'` de Macro.lean.  Que eso pase siempre en la corrida real no\n"
       "esta demostrado aqui.\n-/\n\nnamespace H3006\n\nopen TM\n\n")
print(cab + '\n'.join(out) + '\nend H3006\n')
