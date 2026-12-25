#!/bin/bash
# Verifica bb6/contador3006 desde cero, en un directorio temporal nuevo (alrededor de un minuto con 4 nucleos).
# uso: LEAN=/ruta/a/bin/lean bb6/contador3006/verificar.sh /ruta/a/busy-beaver-explorer
#   El segundo repositorio es fractal-geometry-explorer/busy-beaver-explorer (solo lectura), commit a2d812c07.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; UP="$1"; COMMIT=${COMMIT:-a2d812c07}
M=1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---; X=1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RF---
LEAN=${LEAN:-lean}; LEANLIB="$(dirname "$(command -v "$LEAN")")/../lib/lean"
T="$(mktemp -d)"; echo "directorio limpio: $T"; mkdir "$T/bin" "$T/sal"
git -C "$UP" archive "$COMMIT" tools/lean tools/py "holdouts/$M" | tar -x -C "$T"
D="$T/holdouts/$M/lean"; cp "$AQUI"/lean/*.lean "$D/"
for f in sim busca macro giros; do gcc -O2 -Wall -o "$T/bin/$f" "$AQUI/c/$f.c"; done
gcc -O2 -o "$T/bin/erec" "$T/holdouts/$M/c/erec.c"
B="$T/bin"; P="python3 -B $AQUI/py/valida.py"

p1() { "$B/sim" $M 200000000 -e | cmp - <("$B/erec" $M 200000000) && "$B/sim" $X 1000 -e | cmp - <("$B/erec" $X 1000) \
  && "$B/sim" $X 1000 -e | grep -qx "HALT 49"; }
p2() { $P registros "$B" 200000000; }
p3() { $P azar "$B" 5 6 7 8 9; }
p4() { $P paradas "$B" "$AQUI/resultados/paradas.txt"; }
p5() { "$B/giros" 4 3 9 | tail -1 | grep "HALT0 ?0" && "$B/giros" 5 2 9 | tee /dev/stderr | grep -c "^HALT" | grep -qx 1; }
p6() { "$B/macro" largo 30000000 | tee "$T/largo.txt" | grep CONGELA; [ "$(grep CONGELA "$T/largo.txt" | grep -oE '[0-9]+$' | tr '\n' ' ')" = "27080 84018 " ]; }
p7() { for f in MarPara Trio; do ! grep -nwE 'sorry|admit|axiom|native_decide|implemented_by|extern|unsafe|opaque' <(sed '/^\/-!/,/^-\//d' "$AQUI/lean/$f.lean") || return 1; done; }
p8() { cd "$D" && LEAN="$LEAN" LEANLIB="$LEANLIB" LEAN_CACHE=off ../../../tools/lean/check.sh . Machine.lean Gadgets.lean Macro.lean MarPara.lean Trio.lean > "$T/lean.txt" 2>&1 \
  || { tail -20 "$T/lean.txt"; return 1; }
  LEAN_PATH="$LEANLIB:$T/tools/lean/out:$D/out" "$LEAN" Axiomas.lean > "$T/ax.txt" 2>&1; cat "$T/ax.txt"
  [ "$(grep -c "axioms" "$T/ax.txt")" = 7 ] && ! grep "depends on" "$T/ax.txt" | grep -vE "axioms: \[(propext|Classical.choice|Quot.sound)(, (propext|Classical.choice|Quot.sound))*\]" \
  && sed 's/(2 \* k + 27)/(2 * k + 28)/' Trio.lean > TrioMal.lean && ! LEAN_PATH="$LEANLIB:$T/tools/lean/out:$D/out" "$LEAN" TrioMal.lean > "$T/mal.txt" 2>&1 \
  && grep -q "omega could not prove" "$T/mal.txt" && echo "control negativo: TrioMal.lean rechazado"; }
p9() { "$B/macro" ab "<5> S <1> S <0> 1 <2> S <4> S <6> S <3> S <2>" 3 | tee /dev/stderr | grep -q "A 2 (primero 0)  B 1 (primero 3)" \
  && PAT=1 "$B/macro" ventchk 1 2000 300 | tee /dev/stderr | grep -qE "creaciones [1-9][0-9]*, fuera de la ventana 0$" \
  && "$B/macro" peligro 3000000 | tee /dev/stderr | grep -E "^PELIGRO" | awk '{print $3}' | tr '\n' ' ' | grep -qx "395 399 400 " \
  && "$B/macro" barre "<1> S <2> 0 <5> S <6> S <10> S <9> S <4>" -1 4 4 2000 | grep -q "paran 1,"; }
p10() { python3 -I "$AQUI/py/gen_trio.py" "$T" 2> "$T/gen.txt" | cmp - "$AQUI/lean/Trio.lean" && echo "Trio.lean = salida de gen_trio.py" \
  && python3 -I "$AQUI/py/ctl_trio.py"; }
N=("" "sim.c = erec.c hasta 2e8 pasos, y el mutante para en 49" "motor macro = corrida real, celda a celda" \
 "motor macro = simulador directo en 500 arranques" "las 13 cintas de forma general paran" \
 "con 5 bloques o menos, un solo patron de parada" "la corrida real congela un 1 (refuta H2)" "Lean sin atajos" "Lean compila sin cache; axiomas" \
 "fases 8-11: controles de patrones, ventana y peligro en la corrida real" \
 "fase 14: Trio.lean se regenera igual; control del trio con el simulador directo")
for i in 1 2 3 4 5 6 7 8 9 10; do ( set +e; ( set -e; p$i ) > "$T/sal/$i" 2>&1; echo $? > "$T/sal/$i.r" ) & done; wait
R=0
for i in 1 2 3 4 5 6 7 8 9 10; do echo "== $i. ${N[$i]}"; tail -8 "$T/sal/$i"; if [ "$(cat "$T/sal/$i.r")" = 0 ]; then echo ok; else echo FALLO; R=1; fi; done
[ $R = 0 ] && echo "TODO OK" || echo "HAY FALLOS"; exit $R
