# 3006: por qué la forma de la cinta no basta

Máquina `1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---` (bbchallenge id 3006). Trabajo de MAR (TecNM), 24 dic 2026.
**La máquina sigue sin decidir.** Aquí hay un resultado parcial verificado y la razón por la que se para.

## La máquina

Cada vez que la cabeza llega a una celda nueva por la derecha en estado E, la cinta es una lista de bloques
`<n> = (10)^n` separados por `S = 01100`, con algún *defecto* (`0` o `1` en lugar de `S`). El último defecto es el
*activo* y los demás están *congelados*. Esta lectura y las cuatro reglas genéricas en Lean son del otro equipo
(busy-beaver-explorer).

## Demostrado (Lean, solo el núcleo)

- **`forma_general_para`** (`lean/MarPara.lean`): `<1> S <2> 0 <5> S <6> S <10> S <9> S <4>` para en el paso 137.980.
  Tiene todos los bloques mayores que 0 y un solo defecto. Por tanto "bloques, separadores y un defecto" no sirve por
  sí solo como invariante de no parada. El otro equipo tenía el resultado análogo para la gemela
  `1RB1RF_1RC0RE_1LD0RB_1RE0LC_1RA0LE_0RC---`; en sus archivos de 3006 no aparece.

## Calculado (motor propio, comprobado contra el simulador directo)

- **Modelo macro completo** (`c/macro.c`): un registro cuesta O(1). Es igual a la corrida real en 12.426 registros y a
  500 arranques al azar (46.615 registros), celda a celda.
- **Patrón de parada**: con contextos izquierdos de hasta 5 bloques pequeños hay uno solo, `<1> 0 1 1 1 <1> 0`.
- **13 cintas de la forma general que paran**, en 13 millones de arranques al azar.
- **La corrida real congela un `1`** en los registros 27.080, 84.018 y 30.834.986.739, contados desde el paso 431.
- **Las fusiones no se acaban**: siguen apareciendo en casi todas las octavas hasta 2^32 registros.

## Observado, sin explicar

- Con todos los bloques >= 2 al principio no paró ninguno de 80 millones de arranques. Tampoco paró ninguno de los
  33,5 millones de la clase G (bloques ≡ 2 mod 4). La búsqueda dirigida llega al contexto `<1> 0 1 1 1`, pero no a la
  última coincidencia. No se sabe si paran.

## Por qué se para aquí (inferencia)

Las hipótesis H1, H2 y H3 fallan por la misma razón. La parada pide que varios bloques se agoten en el mismo registro,
y eso depende de los tamaños exactos, no de la forma de la cinta. Un invariante de forma, con clases de tamaño o
restos, no ve esas igualdades. Haría falta conocer la aritmética de la órbita real, y no se ha encontrado una ley
para ella. No es una prueba de que no exista: H4 sigue abierta y es el mejor punto para continuar.

## Fases 8 a 12: el punto abierto (H4)

- **Calculado.** El patrón `<1> 0 <x> [d]`, del que sale el principio de la parada, aparece en la corrida real solo
  en los registros 395, 399 y 400 (4.458 millones de registros).
- **Calculado.** Las 23,5 millones de etapas reales (sin defecto activo) tienen todos sus bloques >= 2.
- **Calculado.** Tres invariantes de forma más no son cerrados: no hay `<1> S`, no hay `<1>` antes de un separador
  congelado, y etapas con bloques >= 2. En ningún caso la salida para.
- **De otros.** Las etapas son rachas de bloques 4^k − 2; esto ya lo describe el README del otro equipo.
- **Inferencia.** Caen por la misma razón que H1 a H3. Un invariante útil tendría que llevar la estructura de contador
  completa. H4 sigue abierta.

## Fase 13: la 3006 con las herramientas de la gemela

- **De otros.** La 3006 es la tabla de la gemela 75404 arrancada en otro estado (lo dice su README).
- **Calculado, con su simulador** (`go/fsim.go`, sus saltos validados, no demostrados; `gemela/correr.sh` lo aplica
  con un parche de 8 líneas): la 3006 llega a 10^5000 pasos sin parar. Hay 16 tríos `1 1 1`, siempre con dos copias
  o más a la izquierda (`b a^2` o `b a^14`), y en los 16 el contrafactual acaba sin parada.
- **Calculado.** El `No1111` de DeepMind no habla de celdas: en la corrida real hay `1111` en millones de pasos.
- **Inferencia.** La prueba quedaría en dos piezas. (A), local: un trío con dos copias o más a la izquierda nunca
  para. (B), global: en la corrida nunca hay una sola copia a la izquierda de un cursor varado.

## Fase 14: pieza (A) en Lean

- **Demostrado** (`lean/Trio.lean`, generado por `py/gen_trio.py` con `bbtools.symtm` del otro equipo; solo
  `propext` y `Quot.sound`):
  - `trio_dos_copias`: con `L <k+2> 0 1 1 1 <1> [0]` (para todo k, Y, L, R), si L devuelve las dos señales estándar
    que recibe, `D` sale por la derecha. La llegada no para.
  - `trio_una_copia`: con `L S <1> 0 1 1 1 <1> [0]` y las mismas dos devoluciones, para.
  - `trio_borde_para`: `0^inf <1> 0 1 1 1 <1> [0]` para (análogo de su `tohalt` en la gemela).
  - `trio1_tras0`, `trio1_tras1`: con `<j+2> 0` o `<j+2> 1` delante de `<1>`, no para.
- **Calculado.** Simulador directo, 400 cintas por caso: los cinco resultados se cumplen (`py/ctl_trio.py`).
- **Observado.** En el árbol simbólico de llegadas (hasta 15 fichas), las 90 hojas que paran tienen el patrón de una
  copia (`py/arbol_eventos.py`).
- **Abierto.** (B): que en la corrida real delante de cada trío haya siempre dos copias o más.

## Cierre (25 dic 2026)

Cerrada sin decidir, por decisión de MAR. Resultado: la pieza (A) en Lean, nivel "medio" del traspaso. Abierta: la
pieza (B), global. Nada se envió al otro equipo.

## Comprobar

```sh
LEAN=/ruta/a/lean bb6/contador3006/verificar.sh /ruta/a/busy-beaver-explorer
```

Tarda alrededor de un minuto. `comprobacion.json` lista cada afirmación, cómo comprobarla y qué la refutaría.
`ESPECIFICACION.md` guarda las hipótesis escritas antes de cada experimento y sus resultados.
