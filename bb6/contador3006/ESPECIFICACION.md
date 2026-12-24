# 3006: especificación antes de cada cálculo

Máquina: `1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---` (bbchallenge id 3006, grupo G05 del otro equipo).
Trabajo de MAR (TecNM). Las reglas genéricas en Lean (`lean/Macro.lean`, `lean/Gadgets.lean`) son del otro equipo
(repositorio busy-beaver-explorer, carpeta `holdouts/1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---`, commit a2d812c de main).

## Por qué esta máquina (24 dic 2026)

- Sigue abierta: no aparece en `progress.json` como decidida. La wiki de bbchallenge no la menciona; la misma
  búsqueda sí encuentra Antihydra (control positivo).
- El otro equipo no la toca desde el 8 dic 2026, y ninguna rama de su repositorio tiene trabajo posterior sobre ella
  ni sobre sus dos gemelas.
- La parte abierta es estrecha: las reglas genéricas ya están en Lean. Faltan los eventos y un invariante de las
  configuraciones macro. No es un problema de tipo Collatz ni Erdős.
- Riesgo conocido: su gemela `1RB1RF_1RC0RE_1LD0RB_1RE0LC_1RA0LE_0RC---` (la misma tabla, que arranca en otro
  estado) tiene cintas "de la misma forma" que paran (Lean, otro equipo). La forma sola no basta: el invariante
  tiene que usar algo más.

## Fase 0: herramientas (hecho)

**Qué se mide.** `c/sim.c` es un simulador propio, escrito aparte del `erec.c` del otro equipo. Imprime cada
registro E: la cabeza en una celda nueva por la derecha, en estado E, leyendo 0, con un 1 a su izquierda.

**Controles.**
1. Con `-e`, su salida es idéntica byte a byte a la de `erec.c` hasta 2·10^8 pasos: 12.436 registros (hecho, igual).
2. Un mutante (`0RE---` cambiado a `0RF---`) para en el paso 49 en los dos simuladores (hecho, igual).
3. La salida del mutante difiere de la de 3006 (control negativo, hecho).

**Lean.** Sus cuatro archivos compilan sin caché con Lean 4.34: `Machine`, `Blank`, `Gadgets`, `Macro` (hecho).

## Fase 1: catálogo de transiciones entre registros (observación)

**Qué se mide.** Para cada par de registros consecutivos se calcula la reescritura mínima entre ellos, en fichas.
Las fichas son: bloque `<n>` = (10)^n, `S` = 01100, y las celdas `0` y `1` sueltas.

**Definición exacta.**
- Las dos cintas se alinean por la posición absoluta de su celda izquierda (OFFSET).
- Se quita el prefijo común de celdas, redondeado hacia atrás al inicio de ficha.
- Se quita el sufijo común de fichas, sin contar la última ficha (el último bloque cambia en cada registro).
- La regla se escribe con los valores exactos hasta 8. Los bloques mayores se escriben como variables, con su
  diferencia.

**Para qué.** Para saber cuántos tipos de evento hay y qué valores pequeños aparecen junto a cada separador que no
es `S`. De ahí sale la hipótesis del invariante.

**Qué la refutaría.** Una transición que no encaje en ninguna clase del catálogo. Un bloque menor que 2 justo a la
derecha de un defecto en el momento del giro: eso es lo que exige la parada.

**Resultado (observado, 12.435 registros, 2·10^8 pasos).** Todo defecto congelado (los que no son el último) es un
solo `0`. El defecto activo es `0`, `1`, `01`, `00` o `011`. La vecina `1RB1RF…` lleva cursores `1` congelados; esta
corrida no.

## Fase 2: hipótesis H1, la forma general no para

**Configuración general.** `n0 s1 n1 s2 … sk nk 1 E>0`, con cinta en blanco a los lados, donde:
- cada `ni` es un bloque `(10)^ni`, con `ni >= 0`;
- hay un defecto activo `sj`, que es `0` o `1`;
- los separadores a su izquierda son `S` o `0`, y los de su derecha (la zona) son todos `S`.

**H1.** Ninguna configuración general con bloques `>= c` para, para alguna cota `c` pequeña por posición.

**Experimento.** `c/busca.c` recorre todas las configuraciones con pocos bloques y valores pequeños, y también al
azar con valores mayores. Las corre un número fijo de pasos y apunta las que paran.

**Qué refuta H1.** Una configuración general que para. En ese caso se mira qué condición la separa de la corrida real.

**Qué no demuestra.** Que ninguna pare en N pasos es una observación, no una prueba. La prueba es el cierre de la
forma bajo la máquina, en Lean.

**Controles antes de lanzar.**
1. Positivo: una cinta que para de forma segura, `D>1 0 1 1`, tiene que dar HALT.
2. Reproducción: desde el registro real del paso 3513, el registro número k siguiente tiene que coincidir con el de
   `sim.c`.

**Resultado de H1 (observado).** Cerca de 10.000 configuraciones generales, ninguna para (de 10^5 a 10^6 pasos cada
una). Aviso: la gemela `1RB1RF…` para con tres cursores `1` juntos (Lean, otro equipo). H1 puede ser falsa con
cintas más raras, que lleven `1` congelados.

## Fase 3: H2, la corrida real nunca congela un `1`

**H2.** En la corrida desde cinta vacía, cada vez que el último bloque se agota (z = 0, zona de dos o más bloques) el
defecto activo que queda congelado es `0`, no `1`.

**Por qué importa.** Las reglas de giro (`py/giro.py`, `py/giro2.py`) son casos finitos. Las que siguen más a la
izquierda, camino de la parada, necesitan un `1` congelado.

**Experimento.** `c/macro.c`: lista enlazada de bloques, un registro cuesta O(1), y los pares de registros genéricos se
saltan en bloque.

**Control obligatorio.** Sin saltos, cada registro tiene que ser igual, celda a celda, al de `sim.c` hasta 2·10^8
pasos. Con saltos, la cinta final en el mismo registro tiene que ser la misma.

**Qué refuta H2.** Un solo agotamiento con el defecto activo en `1`.

**Resultado de H2: refutada (calculado).** La corrida real congela un `1` en los registros 27.080, 84.018 y
30.834.986.739 (contados desde el paso 431). La corrida llegó a 6·10^10 registros; el sistema la cortó por memoria.

**Patrón de parada (calculado, no demostrado).** `c/giros.c` prueba todos los contextos izquierdos de 2 a 7 bloques
pequeños con separadores `S`, `0` y `1`. Con 5 bloques o menos hay uno solo que para: `<1> 0 1 1 1 <1> 0`, tres celdas `1`
seguidas. (Corrección: una primera lectura de la salida dio mal este patrón.) Con 6 y 7 bloques todos llevan tres o más
`1` seguidos.

## Fase 4: H3, la fase solo se rompe en fusiones

**Fase.** En una zona de dos o más bloques, `d = 1` va con `z ≡ 0 (mod 4)` y `d = 0` con `z ≡ 2 (mod 4)`. Con la fase
buena, z se agota con `d = 1` y el defecto congelado es `0`.

**Qué se mide.** Cada cuánto ocurre cada tipo de evento (fusiones, `z = 1`, congelar un `1`) por década de registros, y
la fase en cada registro no saltado.

**Qué la confirma.** Que la fase solo cambie en fusiones o en eventos `z = 1`, y que estos se acaben.
**Qué la refuta.** Que las fusiones o los `z = 1` sigan apareciendo a un ritmo estable.

**Resultado de H3: refutada (calculado, 3·10^8 eventos, hasta 2^32 registros).** Hay fusiones y eventos `z = 1` en
casi todas las octavas, sin señal de que se acaben.
Lo que no se midió: la fase registro a registro. Solo se contaron los eventos.

## Fase 5: H1 a fondo

**Pregunta.** Desde una configuración general sin `1` congelados, ¿se llega a un giro que lea `1 <0> 1 <1> 0` (el
principio del patrón de parada)?

**Experimento.** `macro h1`: arranques al azar en el motor macro. Las reglas que faltan son justo los giros que pasan
por encima de dos o más `1`. Cada arranque que llega a una se imprime y se comprueba después con el simulador directo.

**Control.** 300 arranques al azar, 60 registros cada uno: el motor macro y `busca reg` tienen que dar las mismas cintas.

**Qué refuta H1.** Un arranque que para en el simulador directo.

**Resultado de H1: refutada (calculado).** Control: 500 arranques, 46.615 registros iguales. En 13 millones de
arranques paran 13, y los 13 paran también en el simulador directo. Uno no tiene `1` ni bloques vacíos:
`<1> S <2> 0 <5> S <6> S <10> S <9> S <4>`, para en el paso 137.980.

**Clase G** (bloques ≡ 2 mod 4, separadores `S`, un defecto, fase buena): 0 paradas en 33,5 millones de arranques,
con 182.213 tríos `1 1 1` en los 23 millones en que se contaron. En la clase general, 3 paradas con 27.525 tríos.

## Fase 6: H4, con bloques >= 2 no para

**Motivo.** El patrón de parada pide un bloque de exactamente 1 a la izquierda del trío.
**Experimento.** `macro m2`: arranques generales con todos los bloques >= 2.
**Qué la refuta.** Un arranque que para, confirmado con el simulador directo.
**Qué se concluye si se refuta.** Ninguna condición que solo mire tamaños pequeños al principio basta: haría falta la
aritmética exacta de la órbita.

**Resultado al azar (calculado).** 0 paradas en 80 millones de arranques con bloques >= 2 (semillas 53, 61, 62, 63,
64). Unos 670.000 tríos, ninguno en el contexto `<1> 0 1 1 1`. Las semillas 51, 52 y 54 se cortaron por tiempo y no
cuentan.

**Búsqueda dirigida (`macro sube`).** Escalada sobre arranques con bloques >= 2, separadores `S` y un solo defecto. La
nota es 2k si hay `<1> 0` seguido de k celdas `1` congeladas y 2k-1 si la última es la activa. Se cambia uno o dos
bloques y se acepta si la nota no baja. **Refuta H4** una parada confirmada con el simulador directo.

**Resultado de la búsqueda dirigida (calculado).** Nota 5 alcanzada: `<1> 0 1 1 1`, con el tercer `1` activo. Ejemplo:
`<5> S <12> S <5> 1 <9> S <5> S <3> S <3> S <10> S <9> S <8> S <6> S <7> S <6> S <4> S <4> S <8>`; el simulador directo
muestra ese contexto en el paso 213.181.229. No se llegó a la nota 6: haría falta que la zona se agotara en ese mismo
registro, y el menor z visto fue 1624. **H4 queda abierta: ni probada ni refutada.** Queda refutada la idea que la
motivaba, que el bloque a la izquierda del trío nunca puede valer 1.

## Fase 7: la forma general puede parar, en Lean (demostrado)

`lean/MarPara.lean`, `forma_general_para`: el núcleo de Lean corre los 137.980 pasos de
`<1> S <2> 0 <5> S <6> S <10> S <9> S <4>` hasta la parada, sin `native_decide`.
