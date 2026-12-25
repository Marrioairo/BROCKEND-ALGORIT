#!/bin/bash
# nacimientos.sh: toda la cinta a la izquierda del cursor en cada nacimiento a mitad de separador, corrida de la 3006.
# Usa fsim.go del otro equipo (solo lectura) con q0.patch e izq.patch. Sus saltos estan validados, no demostrados.
# uso: gemela/nacimientos.sh /ruta/a/busy-beaver-explorer [DIGITOS]     (por defecto 700, unos segundos)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; UP="$1"; D=${2:-700}; COMMIT=${COMMIT:-badde149a}; GO=${GO:-go}
G=holdouts/1RB1RF_1RC0RE_1LD0RB_1RE0LC_1RA0LE_0RC---/go; T="$(mktemp -d)"
git -C "$UP" archive "$COMMIT" "$G" | tar -x -C "$T"; cd "$T/$G"
patch -s fsim.go < "$AQUI/q0.patch"; patch -s fsim.go < "$AQUI/izq.patch"; "$GO" build -o fsim .
Q0=D ./fsim "$D" quiet > q.txt 2> err.txt
grep "^IZQ" q.txt | sed -E 's/\^[0-9]{12,}/^N/g'
