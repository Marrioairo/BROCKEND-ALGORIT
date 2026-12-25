#!/bin/bash
# Verifica bb6/p2largo desde cero, en un directorio temporal nuevo.
# uso: LEAN=/ruta/a/bin/lean bb6/p2largo/verificar.sh /ruta/a/busy-beaver-explorer
#   El segundo repositorio es fractal-geometry-explorer/busy-beaver-explorer (solo lectura); se usa su commit 050be45.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
UP="$1"; COMMIT=050be45; M=1RB0LD_0LC0RE_1LA0RD_0RB0LD_1RC1RF_1RA---
LEAN=${LEAN:-lean}; LEANLIB="$(dirname "$(command -v "$LEAN")")/../lib/lean"
T="$(mktemp -d)"; echo "directorio limpio: $T"
git -C "$UP" archive "$COMMIT" tools/lean "holdouts/$M/lean" "holdouts/$M/py/transient" | tar -x -C "$T"
mkdir -p "$T/up/holdouts/$M/py"; cp -r "$T/holdouts/$M/py/transient" "$T/up/holdouts/$M/py/"
D="$T/holdouts/$M/lean"
MIOS="MarVentana MarParidad MarSuma MarNaceReglas MarNace MarXs MarCompone MarSitio MarDesfase MarBarrido MarHolgura MarFina MarFinaP2 Axiomas"
for f in $MIOS; do cp "$AQUI/lean/$f.lean" "$D/"; done

echo "== 1. Los generadores reproducen los archivos byte a byte"
python3 "$AQUI/gen_ventana.py" "$AQUI/cabecera.lean" "$T/v.lean" && cmp "$T/v.lean" "$AQUI/lean/MarVentana.lean"
(cd "$AQUI/nace" && python3 -B gen_mod.py "$T/r.lean" > /dev/null) && cmp "$T/r.lean" "$AQUI/lean/MarNaceReglas.lean"
echo ok

echo "== 2. Sin sorry, admit, axiomas propios ni atajos de evaluacion"
if grep -nwE 'sorry|admit|axiom|native_decide|implemented_by|extern|unsafe|opaque' $(for f in $MIOS; do echo "$D/$f.lean"; done); then
  echo FALLO; exit 1; fi
echo ok

echo "== 3. Compilacion completa (sin cache), primero los archivos del otro equipo"
UPS=$(sed -n 's/.*check\.sh \. //p' "$D/check.sh")
( cd "$D" && LEAN="$LEAN" LEANLIB="$LEANLIB" LEAN_CACHE=off ../../../tools/lean/check.sh . $UPS $(for f in $MIOS; do printf '%s.lean ' $f; done) ) > "$T/compila.txt" 2>&1 \
  || { tail -30 "$T/compila.txt"; echo FALLO; exit 1; }
echo ok

echo "== 4. Axiomas de los resultados principales"
LEAN_PATH="$LEANLIB:$T/tools/lean/out:$D/out" "$LEAN" "$D/Axiomas.lean" > "$T/ax.txt" 2>&1
cat "$T/ax.txt"
N=$(grep -cE "depends on axioms|does not depend on any axioms" "$T/ax.txt"); W=$(grep -c "^#print" "$D/Axiomas.lean")
[ "$N" = "$W" ] || { echo "FALLO: $N de $W teoremas"; exit 1; }
if grep -v "does not depend on any axioms" "$T/ax.txt" | grep -v "depends on axioms: \[\(propext\|Classical.choice\|Quot.sound\)\(, \(propext\|Classical.choice\|Quot.sound\)\)*\]" | grep -q .; then
  echo "FALLO: axioma no permitido"; exit 1; fi
echo ok

echo "== 5. Los calculos exhaustivos dan lo mismo que lo guardado"
(cd "$AQUI/nace" && python3 -B hojas4.py > "$T/h.txt" && python3 -B fb_filas.py > "$T/f.txt")
cmp "$T/h.txt" "$AQUI/nace/hojas_transitorio.txt" && cmp "$T/f.txt" "$AQUI/nace/fb_filas.txt"
echo ok
echo "== 6. Relectura por filas: los calculos dan lo mismo que lo guardado, y el alto abstracto es real"
(cd "$AQUI/relectura" && python3 -B cierre_q0.py > "$T/c.txt" & python3 -B "$AQUI/relectura/trans2.py" > "$T/t.txt" &
 python3 -B "$AQUI/relectura/desf.py" > "$T/d.txt" & python3 -B "$AQUI/relectura/desf2.py" > "$T/e.txt" & python3 -B "$AQUI/relectura/desf3.py" > "$T/g.txt" & python3 -B "$AQUI/relectura/altoc.py" > "$T/a.txt" & wait)
for x in c:cierre_q0 t:trans_alineado d:trans_desfasado e:trans_desfasado2 g:trans_desfasado3 a:alto_concreto; do cmp "$T/${x%%:*}.txt" "$AQUI/relectura/${x#*:}.txt"; done
echo ok
echo "== 7. Regla del extremo del motor (observada): el analisis de los volcados da lo mismo que lo guardado"
(cd "$AQUI/relectura/motor" && python3 -I regla_motor.py "$T" volcados/*.txt.gz > "$T/m.txt")
cmp "$T/m.txt" "$AQUI/relectura/motor/regla_motor.txt"
echo ok
echo "== 8. Holgura por densidad: las pruebas en Python dan lo mismo que lo guardado"
python3 -I "$AQUI/holgura/densidad.py" "$T/up" "$AQUI/contextos" > "$T/hd.txt" && cmp "$T/hd.txt" "$AQUI/holgura/densidad.txt"
python3 -I "$AQUI/holgura/casc_fotos.py" "$T/up" "$AQUI/contextos/contextos.txt.gz" "$AQUI/contextos/contextos_inicio_real.txt.gz" "$AQUI"/holgura/fotos_adversario_*.txt > "$T/hf.txt" && cmp "$T/hf.txt" "$AQUI/holgura/casc_fotos.txt"
python3 -I "$AQUI/holgura/fina.py" "$T/up" "$AQUI/contextos" "$AQUI"/holgura/fotos_adversario_*.txt > "$T/hn.txt" && cmp "$T/hn.txt" "$AQUI/holgura/fina.txt"
python3 -I "$AQUI/holgura/phi_real.py" "$AQUI/contextos/contextos.txt.gz" "$AQUI/contextos/contextos_inicio_real.txt.gz" > "$T/hp.txt" && cmp "$T/hp.txt" "$AQUI/holgura/phi_real.txt"
python3 -I "$AQUI/holgura/carrera.py" "$AQUI/contextos/contextos.txt.gz" > "$T/hc.txt" && cmp "$T/hc.txt" "$AQUI/holgura/carrera.txt"
echo ok
echo "== 9. Controles de los programas de busqueda (contra un simulador aparte)"
gcc -O2 -o "$T/elige" "$AQUI/holgura/elige.c" && python3 -I "$AQUI/holgura/prueba_alto.py" "$T/elige" > "$T/pa.txt" && cmp "$T/pa.txt" "$AQUI/holgura/prueba_alto.txt"
gcc -O2 -o "$T/altod" "$AQUI/holgura/alto_dirigido.c" && python3 -I "$AQUI/holgura/prueba_detector.py" "$T/altod" > "$T/pd.txt" && cmp "$T/pd.txt" "$AQUI/holgura/prueba_detector.txt"
echo ok
echo "TODO OK"
