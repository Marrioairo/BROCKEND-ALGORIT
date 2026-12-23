# Candidata 1: «todo cambio de etapa vuelve a la forma de etapa»

MAR (TecNM), con Claude. 23 de diciembre de 2026. **Ninguna máquina queda decidida.**

Los enunciados `Ev`, `StageChanges` y `not_halts_of_stage_changes` y toda la ley de etapa son de
[busy-beaver-explorer](https://github.com/fractal-geometry-explorer/busy-beaver-explorer) (commit `050be45`).

## Estado de las fuentes
Las 9 máquinas y la candidata 2 figuran como abiertas en su repositorio. busycoq (rama BB6, `2e09779`) sólo las
menciona en equivalencias. Una búsqueda en el foro con dos prefijos no dio reclamos. No se revisaron la wiki ni los
pull requests abiertos de busycoq.

## Demostrado (Lean 4.34, sin `sorry` ni axiomas propios)
1. `not_halts_of_stage_changes` de 1RB0LD_0LC0RE_1LA0RD_0RB0LF_1RC1LA_0RB--- compila desde cero (`LEAN_CACHE=off`);
   también en las cuatro máquinas del punto 3. En las otras cuatro no se recompiló.
2. `stageChanges_iff_events_unbounded` (nuestro): `StageChanges` equivale a «la corrida pasa por eventos infinitas veces».
   Un evento es un patrón local (`ev_of_pattern`: basta `0 [A 0] 1 1 0 1`, con cualquier cinta alrededor).
   La reducción es correcta, pero no quita dificultad: el lema ya contiene que la máquina no se detiene.
3. `event_that_halts` (nuestro): en cuatro máquinas hay una cinta finita con forma de etapa que **se detiene**.

| máquina | pasos completos antes del alto | archivo |
|---|---|---|
| 1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_1LA--- | 68 | `lean/H60779.lean` |
| 1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RA_0LE--- | 87 | `lean/H61234.lean` |
| 1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RA_0LB--- | 89 | `lean/H66280.lean` |
| 1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_0LC--- | 143 | `lean/H9169.lean` |

Estas cintas no provienen de la cinta en blanco: **no** prueban que las máquinas se detengan. Prueban que el lema no
vale para una cinta de etapa cualquiera; una demostración tendría que usar algo propio de la corrida real.

## Calculado (simulador propio, `perturb.c`; 100 000 cintas al azar por máquina, `resultados_perturb.txt`)
- Las cuatro de la tabla: 288 a 2 607 altos cada una; también con palabras de 3 a 4 dígitos (6 a 14 de 10 000).
- En la muestra de `excursiones.c`, todos los altos llegan a menos de 2 000 pasos de que la cabeza rebase el extremo
  derecho, es decir, tras un cambio de etapa. La tasa baja al crecer las palabras: con 4 a 5 dígitos, 0 altos en unas
  10 000 salidas por máquina.
- Las otras cinco (…0LF_1RC1LA_0RB---, …0LC0RE_0LA---, …0LC0RE_1LE---, …1LA0LF_0LC0RA_0RE---, 1RB---_…): 0 altos,
  también en 5 880 cintas pequeñas recorridas de forma exhaustiva hasta 3 000 pasos.
- Su etiqueta «clase S» salió de perturbar sólo la máquina …1LE---, sin items estrechos ni palabras vacías
  (ellos mismos lo advierten). Para las cuatro de la tabla no se sostiene con cintas generales.

## Observado
- Clasificación: el desplazamiento de la celda de evento tomó de 110 a 201 valores distintos, y el rango crece con la
  cinta (`clasifica.c`). No sale una lista finita con esa clave; no excluye una regla con parámetros.
- Algunas corridas no habían vuelto a la gramática completa al acabar el presupuesto (hasta 649 de 3 000 en
  …0LF_1RC1LA_0RB---). No contradice el lema, que sólo pide el patrón local.
- La hermana 1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RA_1LB--- tiene la misma ley de etapa, según ellos, y **sí se detiene**
  (Coq, busycoq `PR_SOMDC23Halt.v`). La ley de etapa por sí sola no basta para descartar un alto.

## Reproducir
`gcc -O3 perturb.c -o perturb && ./perturb TABLA A 40000 100000 11 0 3 3` (cintas, pasos, semilla, anchos, items).
La primera máquina se usa reflejada y renombrada, como en `maquinas.txt`.
Los `.lean` se copian a la carpeta `lean/` de su máquina y se compilan después de `StageReduction.lean`.
