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

## Fase 8: H4, barrido de la coincidencia (25 dic 2026)

**Idea.** La escalada llega a `<1> 0 1 1 1` con el tercer `1` activo. Para congelar ese `1` hace falta que la zona se
agote en ese mismo registro. El último bloque baja 2 por registro y casi no toca el resto, así que basta con barrer su
valor inicial: un z0 con la paridad buena hace que se agote justo ahí.

**Experimento.** `macro barre "CINTA" I DESDE HASTA EVENTOS`: corre la cinta con el bloque I valiendo cada valor del
intervalo. Imprime las que paran y la nota máxima de cada una. Todos los bloques siguen siendo >= 2.

**Control.** `barre` sobre una de las 13 cintas que paran, con su propio valor, tiene que dar PARA. En un barrido
corto, el resultado tiene que coincidir con el del simulador directo.

**Qué refuta H4.** Una cinta con bloques >= 2 que para en el motor y en el simulador directo. Después se demuestra en
Lean, como `forma_general_para`.

**Mecanismo (observado en la traza de `<5> S <1> S <0> 1 <2> S <4> S <6> S <3> S <2>`, `macro traza`).**
1. `<1> S <0> [0]` con la zona agotándose en ese registro deja `<1> 0 <0> 1 <0> 1 <2>`: dos `1` congelados.
2. Más tarde, `<0> 1 <2> [0]` consume el 2 y deja un tercer `1` activo. Otra zona que se agota lo congela:
   `<1> 0 1 1 1 <11>`.
3. El defecto vuelve al bloque 11, que es impar, lo consume hasta 1 y la máquina para.

## Fase 9: H5, el patrón `<1> S` (un bloque de valor 1 con `S` a su derecha)

**H5a.** La corrida real nunca tiene `<1> S` cerca del defecto activo ni del final.
**H5b.** Desde bloques >= 2, `<1> S` aparece muy pocas veces o nunca.

**Medición.** Después de cada registro se miran los 6 nodos alrededor del defecto activo (antes y después del paso) y
los 3 últimos. Se cuentan:
- A = `<1> S`;
- B = `<1> 0 <0> 1` (el principio del patrón de parada).

Para cada aparición nueva de A se guarda la regla que la creó: el tipo de paso y los separadores de alrededor.

**Control.** En la traza de arriba, A tiene que salir en el registro 0 y B en el registro 3.

**Qué refuta H5a.** Un solo A en la corrida real. Entonces `<1> S` no sirve como invariante.

**Resultado de H5 (calculado).**
- Corrida real: 0 apariciones de A en 4.458 millones de registros (2·10^8 eventos). B aparece una vez, en el
  registro 399, con el `1` activo; se funde en el registro siguiente.
- Desde bloques >= 2: 0 arranques con A de 600.000. Con B: 24.286.
- Las 13 cintas de la forma general que paran tienen `<1> S` desde el principio.

## Fase 10: H6, "sin `<1> S`" es un invariante que excluye la parada

**H6a (cierre).** Si una configuración general no tiene `<1> S`, la siguiente tampoco.
**H6b (parada).** Una configuración general sin `<1> S` no para.
H6 implica H4 y, como el registro del paso 431 no tiene `<1> S`, que la corrida desde cinta vacía no para.

**Experimento.** `macro sin1s`: arranques generales con bloques desde 0 y sin `<1> S` al principio. Se mira todo el
nodo cada registro (no solo cerca del defecto) durante los primeros registros, para no perder una creación lejos.
Se cuentan las creaciones de A (con la regla que la creó) y las paradas.

**Control.** Con A permitido al principio, las paradas tienen que seguir saliendo (como en la fase 5).

**Qué refuta H6a.** Una creación de A, confirmada con el simulador directo.
**Qué refuta H6b.** Una parada sin A en ningún momento.

**Resultado de H6 (calculado, 2,3 millones de arranques generales sin A).**
- H6a, refutada en esta forma: A nace en unos 1.000 arranques. Las trazas muestran que nace en el borde izquierdo:
  un `<1>` como primer bloque hace girar la señal en el borde.
- H6b: 0 paradas. Control con A al principio: 3 paradas.

**H6' (con el borde real).** La cinta empieza con `(<2> S)^p`, `p >= 3`, como la corrida real. Medición igual que en
H6, con ese prefijo (`sin1s … PREFIJO`).

**Resultado de H6' (calculado, 2,3 millones de arranques con el borde real `(<2> S)^4`).** A nace en 1.049 arranques y
no para ninguno. Las 88 creaciones distintas que se trazaron pasan todas por la misma transición:
`<1> 0 <0> 1 <1> [0]`, es decir, B seguido de un bloque 1 con un defecto `0` activo. El patrón de parada también
empieza por B. Siguiente pregunta: en qué contextos aparece B y qué bloque queda a su derecha.

**Contextos de B (calculado, 2 millones de arranques con el borde real).** En el 88 % de las apariciones el `1` es el
defecto activo: `<1> 0 <0> [1] …`, y se funde en el registro siguiente. El B congelado sale de `<1> 0 <x par> [d]`
cuando la zona se agota justo en el registro en que x llega a 0. En la corrida real esa situación aparece en el
registro 395 (`<2> S <1> 0 <4> [1]`, z = 220).

## Fase 11: H7, la situación peligrosa solo ocurre al principio de la corrida real

**Medición.** En la corrida real, cada registro con `<1> 0 <x> [d]` (el defecto activo justo después del bloque
derecho de un `0` congelado que tiene un 1 a su izquierda). Se guardan el registro, x, d y z. Lo mismo para
cualquier `<1>` cerca del defecto activo.

**Qué refuta H7.** Que siga ocurriendo en registros tardíos. En ese caso el invariante tendría que comparar x con z,
o sea, aritmética exacta.

**Resultado de H7 (calculado, corrida real, 4.458 millones de registros).** `<1> 0 <x> [d]` solo aparece en los
registros 395, 399 y 400. Hay un `<1>` cerca del defecto activo en 47,8 millones de registros, pero nunca con un `0`
congelado a su derecha después del 400.

**Control de la ventana (calculado).** De 15.505 creaciones globales de U (un `<1>` seguido de un separador congelado),
en 20.000 arranques, todas se ven en la ventana. La ventana no cubre los giros de `reserva`: allí se mira toda la cinta.

**U en la corrida real (calculado, 6·10^7 eventos).** U se ve en la ventana hasta el registro 802.275.340. En 10
muestras de la cinta entera (eventos 2^16 a 2^25) no hay ningún U. La corrida pasa 23,5 millones de veces por una
configuración sin defectos, la última de ellas en el registro 265.970.081.

## Fase 12: etapas = configuraciones sin defectos

**Definición.** Una etapa es una configuración sin defecto activo. Entonces todos los separadores son `S`.
**H8.** En la corrida real, toda etapa tiene todos sus bloques >= 2, salvo quizá el último.
**H8'.** La clase K (etapas con bloques >= 2, salvo el último) es cerrada: desde K se vuelve a K y nunca se para.
**Medición.** En cada etapa: separadores que no son `S`, bloques 0 y bloques 1 (sin contar el último). Corrida real y
arranques al azar en K.
**Qué refuta H8.** Una etapa real con un bloque < 2. **Qué refuta H8'.** Una parada desde K, o una etapa con un
bloque < 2.

**Resultado de H8 (calculado).**
- Corrida real, 4.288 millones de registros, 23,5 millones de etapas: ninguna etapa con un bloque < 2. Se miraron los
  12 primeros nodos de cada etapa y la cinta entera en 25 etapas (las 2^k). Salida: `resultados/etapas_real.txt`.
- H8' refutada: desde K al azar salen de K 352 de 300.000 arranques (8 bloques, valores hasta 9) y 61 de 100.000 (14
  bloques, valores hasta 30). Todas en el borde izquierdo y en el primer barrido, con la forma `<2>^2 S <0> S <46> …`
  (o `<35>`). Ninguna para.
- Estructura de las etapas reales (observada): rachas de bloques 4^k − 2 (2, 14, 62, 254, …) con bloques sueltos entre
  ellas. **Esto ya lo describe el otro equipo** en su README ("The blocks settle on the values 4^k − 2"). Lo nuevo aquí
  es solo la medida de las etapas y que la clase K, sin más estructura, no es cerrada.

**Defectos en la corrida real (calculado, 4.318 millones de registros).** Hay hasta 8 defectos a la vez; 3 o más hasta
el registro 4.173.861.216. Bloque x = 1 justo antes del defecto activo con separador `0` o `1`: 60 registros.

## Por qué se para otra vez (inferencia)

Las fases 9 a 12 probaron tres invariantes de forma más: no hay `<1> S` (H6), no hay `<1>` antes de un separador
congelado (U) y la clase de etapas K (H8'). Ninguna es cerrada, y caen por la misma razón que H1 a H3: se sale de la
clase cuando la zona se agota en el mismo registro en que un bloque llega a 0. Es una coincidencia de tamaños
exactos. La corrida real evita esas salidas en todo lo medido, pero para demostrarlo hace falta un invariante que
lleve la estructura de contador del otro equipo (rachas de 4^k − 2, hasta 8 defectos anidados y bloques sueltos
arbitrarios). Es un proyecto grande y no se sabe si cierra.

## Fase 13: la 3006 con el simulador de la gemela (25 dic 2026)

**Hecho, del otro equipo (su README de la 3006, líneas 146 a 149); comprobado aquí con `py/renombra.py`.** La gemela
75404, `1RB1RF_1RC0RE_1LD0RB_1RE0LC_1RA0LE_0RC---`, es la misma tabla que la 3006 con los estados renombrados (3006 →
gemela: A→D, B→E, C→A, D→B, E→C, F→F). La 3006 es la gemela arrancada en su estado D sobre cinta vacía. Ellos vieron
que no hay configuración común en los primeros 10^7 pasos; aquí, ningún registro E común en los primeros 4·10^8
(`funde.c`, con control positivo).

**Idea.** El otro equipo tiene para la gemela un simulador exacto acelerado (`go/fsim.go`, suyo). Sus saltos están
validados, no demostrados, y con él llegaron a 10^7500 pasos. También tienen un análisis de qué "tríos" pueden acabar
en parada. Como la tabla es la misma, basta con cambiar el estado inicial a D.

**Cambio.** En una copia fuera de su repositorio, el estado inicial pasa a leerse de la variable Q0 (por defecto A). No
se toca nada más.

**Controles antes de usarlo.**
1. Con Q0 sin poner, el resultado tiene que ser el mismo que con su programa sin cambiar.
2. `check0` con Q0=D: su motor contra su simulador celda a celda, en cada visita del extremo derecho.
3. Con Q0=D, `check1` y `check2`: el llenado en bloque y los saltos contra el motor simple.
4. Independiente: los pasos de los primeros registros E con Q0=D tienen que ser los de `c/sim.c -e` para la 3006.

**Qué se mide.** Hasta dónde llega sin parar, los nacimientos, los tríos y su contrafactual (`cf`). **Qué refuta.** Un
HALT confirmado.

**Resultado de la fase 13.** Los cuatro controles pasan (`gemela/correr.sh`):
1. sin Q0, la salida es igual a la del programa original;
2. `check0` con Q0=D: 40.969 visitas comparadas celda a celda hasta 10^9 pasos;
3. `check1` (261.466 comparaciones hasta 1,1·10^13) y `check2` (1.507 comparaciones hasta 10^16, con 27 saltos);
4. control independiente: de los 408 registros que vuelca su motor, 403 caen en mis registros E de `c/sim.c` (con un
   paso de diferencia en la cuenta). Los otros 5 (pasos 114, 40.493.607, …) son registros intermedios, con estado D
   leyendo 0, que mi definición no cuenta; su `check0` sí los compara celda a celda.

**Corrida (calculado con saltos validados, no demostrados).** La 3006 llega a 10^5000 pasos sin parar
(`resultados/gemela_q5000.txt`): 51.279 nacimientos de cursor, 97 a mitad de un salto de separador, y 16 visitas con
tres cursores `1 1 1` juntos (el "trío", la forma que hace falta para parar).
- A la izquierda del trío está siempre `b a^2` (15 veces) o `b a^14` (1 vez), nunca una sola copia `b a`. Según el
  análisis del otro equipo para la gemela, con dos copias o más el trío no para (comprobado por ellos para colas de
  hasta 30 bloques, no demostrado).
- El contrafactual (que el bloque final se agotara justo en esa visita) acaba en "destroyed" las 16 veces.
- El bloque final tiene entre 617 y unas 2.500 cifras en cada trío: muy lejos de agotarse.

**Por qué la gemela no para el `No1111` de DeepMind (calculado).** En la corrida real hay `1111` en las celdas en
4.576.972 de los primeros 2·10^8 pasos (`c/c1111.c`). Su invariante habla de su codificación, no de las celdas; como
dijo el otro equipo, no decide nada.

## Lo que esto cambia en el plan (inferencia)

Las herramientas de la gemela sirven tal cual para la 3006: misma tabla, misma estructura de cola. El problema queda
más afinado. Una prueba de que la 3006 no para necesitaría:
- (A) demostrar que un trío con dos copias o más a la izquierda nunca para, para cualquier cola a su derecha (el otro
  equipo lo tiene comprobado hasta 30 bloques, no demostrado);
- (B) demostrar que en la corrida real, a la izquierda de un cursor varado, nunca hay una sola copia.

(A) es local con una cola libre a la derecha y parece abordable en Lean con sus reglas locales, que valen para la
3006 al renombrar. (B) sigue siendo global: es el mismo tipo de invariante que falló en las fases 9 a 12, aunque ahora
sobre un objeto más concreto.

## Fase 14: pieza (A), el trío de unos junto al defecto activo (25 dic 2026)

**De dónde sale (del otro equipo).** El README de la gemela 75404 dice que una parada necesita tres cursores `1`
juntos con un cursor `0` llegando a su derecha, y una sola copia de `a` delante del cursor varado. Con `a^2` o más,
dicen que la llegada no para, pero solo lo comprobaron con números (`haltq.py sizes 30`). Su Lean tiene las
condiciones suficientes de parada (`tohalt`, `triple_halts`, `esc_halts`), no esa dirección.

**Enunciado (A), escrito antes del cálculo.** La señal llega al defecto activo `0` con cuatro unos a su izquierda:
`V 0 1 1 1 1 0 0 A> 1 (10)^(Y+2) 1 R`, la forma de `to_turn` de Macro.lean. Si V termina en `<k+2>` (dos copias o más),
esa llegada no para la máquina y `D` sale por la derecha. L, lo que hay a la izquierda de V, es una caja negra: al
recibir la señal estándar `A> 1 (10)^P 1 W`, la devuelve como `D> W`. Eso es lo que hacen `turn0'`, `turn1'` y
`dpass` con `dunit'`.

**Qué lo refuta.** Una cinta con `<k+2> 0 1 1 1 <1> [0]` que pare en ese registro en el simulador directo.

**Controles.**
- `symtm.prove` reproduce su `turn0` (2Y+16 pasos) y rechaza una regla falsa (`TouchContext`).
- Contraste: con una sola copia detrás de `S`, o en el borde, tiene que parar, como dice el otro equipo.
- Cada teorema se compara con el simulador directo en 400 cintas concretas, con defectos `0` y `1` a la izquierda.
- Lean tiene que rechazar el archivo con un paso de más (`TrioMal.lean`).

**Resultado (demostrado en Lean, `lean/Trio.lean`, escrito por `py/gen_trio.py`).** Solo usa `propext` y `Quot.sound`.
- `trio_dos_copias` (para todo k, Y, L, R): `L <k+2> 0 1 1 1 <1> [0]`. La señal sale a L (2k+27 pasos), L la
  devuelve (h1), `D` manda otra señal estándar (10 pasos), L la devuelve (h2) y `D` sale por la derecha (2Y+5). No para.
- `trio_una_copia`: `L S <1> 0 1 1 1 <1> [0]`. Con las mismas dos devoluciones de L, la máquina para.
- `trio_borde_para`: `0^inf <1> 0 1 1 1 <1> [0]` para, para todo Y y R, sin hipótesis. Es el análogo en la 3006 de su
  `tohalt` (gemela).
- `trio1_tras0` y `trio1_tras1`: `L <j+2> 0 <1> 0 1 1 1 <1> [0]` y `L <j+2> 1 <1> ...`. `D` sale por la derecha,
  sin hipótesis.

**Control con datos (calculado, `py/ctl_trio.py`).** En 400 cintas por caso: dos copias 400/400 llegan al registro
siguiente; una copia detrás de `S` para 400/400; borde para 400/400; detrás de `<j+2> 0` y de `<j+2> 1`, 400/400 llegan.
El registro en el que para `forma_general_para` es `<1> 0 1 1 1 <1> [0] <46> S <93> S <182>`, con el borde a la
izquierda: es el caso `trio_borde_para`.

**Observación (calculada, `py/arbol_eventos.py`, `resultados/arbol_eventos_15.txt`).** El árbol simbólico de las
llegadas a un defecto `0` (zona de dos bloques o más, ventanas de hasta 15 fichas, L y R arbitrarios) tiene 90 hojas que
paran. Las 90 tienen cuatro unos seguidos con una sola copia (`<1> 0 1 1 1 1 0`), o seis unos: en 87 junto al defecto
activo y en 3 más a la izquierda. Las
demás hojas no paran o siguen abiertas: 8.765 llegan al límite de profundidad. No es una demostración de que no haya
otras paradas.

**Lo que esto cambia en el plan.** (A) está hecho, con hipótesis explícitas sobre L. Para decidir la máquina falta (B),
que es global: en la corrida desde cinta vacía, delante de cada trío hay dos copias o más. Lo observado es `<2>` o
`<14>` en la gemela, hasta 10^5000 con saltos no demostrados. Es el mismo punto que el otro equipo deja abierto
("the global schedule"). (B) choca con el mismo obstáculo que las fases 8 a 12: hace falta un invariante de la
corrida real que sea cerrado.

## Cierre (25 dic 2026)

MAR decidió cerrar la 3006 sin decidir. Queda (A) demostrado en Lean, condicional a que L devuelva las señales
(fase 14). (B), que delante de cada trío haya siempre dos copias o más en la corrida real, queda abierta. Choca con el
mismo obstáculo que H1, H4, H6 y H8': ninguna clase de cintas probada resultó cerrada. Nada se envió al otro equipo.

**Qué falta para decidirla.** (1) Quitar las hipótesis h1 y h2: que L siempre devuelva la señal. (2) Que toda parada
pase por un trío con una sola copia; el árbol deja 8.765 hojas abiertas. (3) La pieza (B). Según el README de la
gemela, para (B) basta demostrar dónde nacen los tríos (solo en las series `(b a^2)^N` y `(b a^14)^N` del extremo
izquierdo), sin importar cuándo. La recurrencia exacta del contador es el otro camino que proponen.

## Después del cierre: dónde nacen los cursores varados en la 3006 (25 dic 2026)

**Por qué.** La frase de arriba ("solo en las series `(b a^2)^N` y `(b a^14)^N`") es del otro equipo y habla de la corrida
de la gemela. En la 3006 no se había contado. Es una medida exploratoria: no se escribió hipótesis antes.

**Resultado (calculado con saltos validados, no demostrados).** `gemela/lugar.py` sobre `resultados/gemela_q5000.txt`:
de 97 nacimientos a mitad de separador, el bloque vecino está en una serie de 2 copias en 87, de 14 en 7, de 254 en 2 y
de 1022 en 1. **La frase no vale para la 3006.** Nunca hay una sola copia. Con la cinta izquierda entera
(`gemela/nacimientos.sh`, `resultados/nacimientos_1400.txt`, 27 nacimientos hasta 10^1400), en 24 lo único que hay a la
izquierda es `1 a (b a^2)^N`. En los otros 3 hay antes otras series, bloques sueltos (`b a^10`, `b a^28`, `b a^190`) o,
una vez, otro cursor varado.

**Inferencia.** Que nazcan en series puede ser solo frecuencia: casi todos los separadores están en series enormes y los
bloques sueltos son pocos. Entonces no habría una regla de "en qué serie", y (B) tendría que ser: en esos nacimientos no
existe un bloque de una sola copia donde pueda quedar un cursor.
