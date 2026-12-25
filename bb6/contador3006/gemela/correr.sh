#!/bin/bash
# correr.sh: el simulador exacto acelerado de la gemela 75404 (go/fsim.go, del otro equipo) aplicado a la 3006.
# La 3006 es la misma tabla arrancada en el estado D de la gemela (py/renombra.py). El parche q0.patch solo hace que
# el estado inicial se lea de la variable Q0. Su codigo no se copia aqui: se saca de su repositorio, en solo lectura.
# uso: gemela/correr.sh /ruta/a/busy-beaver-explorer [DIGITOS]     (por defecto 400: hasta 10^400 pasos, ~1 min)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; UP="$1"; D=${2:-400}; COMMIT=${COMMIT:-badde149a}
GO=${GO:-go}; G=holdouts/1RB1RF_1RC0RE_1LD0RB_1RE0LC_1RA0LE_0RC---/go
T="$(mktemp -d)"; echo "directorio limpio: $T"
git -C "$UP" archive "$COMMIT" "$G" | tar -x -C "$T"; cd "$T/$G"
mkdir o; cp fsim.go cf.go go.mod o/; patch -s fsim.go < "$AQUI/q0.patch"
"$GO" build -o fsim .; (cd o && "$GO" build -o fsim_orig .)
F() { grep -v -i -E "time|seconds|elapsed| s$" "$1"; }
R=0
echo "== 1. sin Q0 el programa cambiado da lo mismo que el original (hasta 10^40)"
./fsim 40 quiet > a.txt; o/fsim_orig 40 quiet > b.txt; cmp <(F a.txt) <(F b.txt) && echo ok || { echo FALLO; R=1; }
echo "== 2. Q0=D, check0: su motor contra su simulador celda a celda hasta 10^9 pasos"
Q0=D ./fsim 9 check0 | tail -1 | tee c0.txt; grep -q "^ok: " c0.txt && echo ok || { echo FALLO; R=1; }
echo "== 3. Q0=D, check1 (llenado en bloque) hasta 10^13 y check2 (saltos) hasta 10^16"
Q0=D ./fsim 13 check1 | tail -1 | tee c1.txt; Q0=D ./fsim 16 check2 | tail -1 | tee c2.txt
grep -q "^ok: " c1.txt && grep -q "^ok: " c2.txt && echo ok || { echo FALLO; R=1; }
echo "== 4. Q0=D, corrida hasta 10^$D con contrafactual de los trios"
Q0=D ./fsim "$D" quiet cf > q.txt; grep -E "^(HALT|TRIPLE|CF)" q.txt | sed -E 's/\| end:.*//' | cut -c1-160 || true
grep -E "^(steps|births)" q.txt | cut -c1-200; grep -q "^HALT" q.txt && { echo "HALT: hay que confirmarlo celda a celda"; R=2; }
[ $R = 0 ] && echo "TODO OK" || echo "HAY FALLOS"; exit $R
