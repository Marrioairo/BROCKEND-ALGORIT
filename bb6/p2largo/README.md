# Candidata 2: 1RB0LD_0LC0RE_1LA0RD_0RB0LD_1RC1RF_1RA---

MAR (TecNM), con Claude. 23 de diciembre de 2026. **La máquina sigue sin decidir.** Hay un lema parcial nuevo, verificado.

Todo lo previo (posición `Good`, P2 largo, cadenas, tabla de desbordamiento, `casc_room`, `ovf`) es de
[busy-beaver-explorer](https://github.com/fractal-geometry-explorer/busy-beaver-explorer), commit `050be45`. Sus 24
archivos Lean de esta máquina compilan desde cero aquí (Lean 4.34, `LEAN_CACHE=off`).

## Punto de partida (de ellos)
La máquina sólo puede detenerse tras un «P2 largo» cuyo acarreo +3 no sea absorbido por la cadena de contadores de la
izquierda. Para descartarlo proponían comparar tiempos: la cadena recién vaciada tarda exponencialmente en llenarse.

## Demostrado (nuestro; `lean/`, sin `sorry`, axiomas `propext`, `Classical.choice`, `Quot.sound`)
**`ceroShape_vuelve`.** Sea la cinta izquierda, desde el extremo,

    0 0 · 10 · (1010)^k · filas cualesquiera (1000 | 1010 | 110) · 1000 · (110)^j · 1101

con `k ≥ 4·(número de bloques 110) + 2`. Entonces el P2 largo vuelve a una posición inofensiva, **aunque la cadena esté
completamente llena**. No hace falta comparar tiempos exponenciales; sólo que el dígito más bajo sea 0.

**`halts_needs_p2_sin_cero`.** Si la máquina se detiene, pasa por un P2 largo que no cumple ni la condición de ellos
(`chainShape`) ni la nuestra (`ceroShape`).

Idea de la prueba:
1. La cadena acepta `m` llamadas normales y luego desborda respondiendo D, F o C, o absorbe (teorema `ovf` de ellos).
2. La ventana es segura en todos los casos salvo uno: `m = 0` con respuesta D (`MarVentana.lean`, `vuelve_casc`).
3. Con un dígito 0, si la respuesta es D, `m` es impar. Un bloque 110 pasa de `m` a `m/3` manteniendo D sólo si 3
   divide a `m`, y entonces `m/3` también es impar; si no, la respuesta deja de ser D para siempre (`casc_impar`).
   Como 0 es par, el caso malo no ocurre.

## Calculado
- Los 256 P2 largos reales que ellos publican (hasta 6.7·10^1251 pasos) tienen todos la forma
  `10 (1000|1010|110)* 1000 (110)^j 1101`, con j de 0 a 4 (`patron.py`). Todos absorben el +3, según ellos.
- 10 571 cadenas de esa forma con `k` libre, llenas o no: ninguna falla (`patron.py`).
- Modelo general (cadena izquierda, motor y contador derecho al azar): 108 000 corridas, más de 36 000 P2 largos,
  **0 altos**, incluso sin la condición sobre `k` (`modelo.c`).
- El lema original de ellos («el +3 siempre se absorbe») sí falla en el modelo general con cadenas cortas: el acarreo
  llega al extremo miles de veces, sin alto. La seguridad no depende sólo de que haya sitio.

## Segunda parte: por qué el dígito bajo es 0

### Demostrado (`lean/MarSuma.lean`; mismos axiomas, sin `sorry`)
En cada ciclo del motor la cadena izquierda recibe 3 llamadas y el contador derecho 1. Por eso no cambia la paridad

    P = (bit más bajo de la cadena, saltando bloques 110) + (suma de los dígitos ternarios hasta la celda desfasada)   mod 2

- **`paridad_p2`.** Si P es par y la cadena acepta las llamadas, la cabeza llega a la celda desfasada con la ventana, un
  bloque `110` por cada dígito derecho (más los que ya hubiera) y **un dígito 0** debajo. Explica también de dónde
  salen los `(110)^j` de los P2 reales.
- **`paridad_vuelve`.** Con `k ≥ 4t + 2`, ese P2 largo es inofensivo.
- **`paridad_x`.** Si entre el motor y el desfase hay bloques `1010`, sólo cuentan los dígitos posteriores al último:
  si suman par, el dígito bajo es 0, sea cual sea la cadena.

### Calculado
- `paridad.c`: contador derecho **alineado** al desbordar, 160 000 corridas hasta el primer P2 largo. 892 074 estados
  del motor con desfase: P par en todos. 19 448 P2 largos: dígito bajo 0 en todos (`resultados_paridad.txt`).
- `paridad_epocas.c`: varias épocas seguidas, 36 000 corridas. 22 002 P2 largos, y **3 con P impar y dígito 1**. En los
  tres el contador derecho ya venía desfasado al desbordar, y ocurre con cualquier `k`. Sin la hipótesis de
  alineación, «P siempre es par» es falso. Ninguna corrida se detuvo.

### Se probó y no sirvió
- Reconstruir hacia atrás los pasados de un P2 largo: el número de pasados crece sin límite, incluso con dígito 1.
- «Basta un 0 en cualquier lugar de la cadena»: falso. Tras un 0, un bloque puede dar `(0, F)` y un dígito 1
  posterior lo convierte en `(0, D)`, el caso malo.

## Tercera parte: el transitorio tras un desbordamiento (en curso)

Objetivo: si el contador derecho está alineado al desbordar, el transitorio acaba con el motor en marcha y, si deja una
celda desfasada, la paridad P es par. **No está demostrado entero.** Estado:

### Demostrado (`lean/MarNaceReglas.lean`, `lean/MarNace.lean`; axiomas `propext`, `Quot.sound`; sin `sorry`)
- 48 transiciones del transitorio, con la cadena izquierda abstracta (solo se usan sus protocolos) y la derecha
  abstracta. Las escribe `nace/gen_mod.py`, que reproduce el archivo byte a byte.
- `modoB`: si la cabeza entra en estado B en un contador alineado de cualquier longitud, el transitorio acaba bien,
  siempre que la cadena izquierda acepte `3^(longitud+1)` llamadas. «Acaba bien» quiere decir que el motor queda en
  marcha con un dígito al pie de la cadena y la derecha es: alineada, o un desfase con P par, o `1 110`, que una sola
  llamada convierte en un bloque `1010` alineado.
- `restos`, `resto1`: los restos que deja el transitorio se leen así.

### Calculado (exhaustivo, `nace/hojas4.py`, `nace/hojas_transitorio.txt`)
Hay 9 casos: 3 respuestas de la cadena (D, F, C) por 3 fases del motor. Se recorre el árbol entero; los dígitos de la
derecha se ramifican al leerlos. **Todas las ramas son finitas**, sin ciclos, altos ni llamadas fuera de protocolo.
Cada hoja es una de estas:
- motor en marcha sobre un contador alineado (sin desfase);
- entrada en modo B (cubierta por `modoB`);
- desfase con P par (`resto1`).

**Corrección (23 dic).** La primera versión (`hojas2.py`) marcaba como visitado, y descartaba sin decirlo, el caso de un
contador que empieza con un bloque x2: el árbol no era exhaustivo. Ahora se sigue: cada bloque x2 inicial pasa a la
cadena izquierda como un dígito 0, sin llamar a la izquierda. Es un paso local, demostrado en `lean/MarXs.lean`
(`xpaso`, `xs_pasan`, por inducción en el número de bloques). Con eso el árbol vuelve a cerrar sin fallos.

**Excepción.** Respuesta F o C, fase `b000`, primer dígito derecho 2 o contador vacío. El pie de la cadena es un
multiplicador `t5`, y P depende de la fila de cabeza de la cadena re-tipada. Con F esa fila es siempre `t16 false`
(`cstep`), así que P queda determinada. Con C puede ser `t18`, y P no se decide localmente.

### Compuesto (`lean/MarCompone.lean`; axiomas `propext`, `Quot.sound`; sin `sorry`)
Siete de los nueve casos: `nace_Da`, `nace_Db` (respuesta D, fases a y b), `nace_Fa`, `nace_Ca` (fase a), `nace_Fc`,
`nace_Cc`, `nace_Dc` (fase c). `nace_Dc` lleva una hipótesis explícita de una celda: la cadena devuelta empieza por 0.
Así empiezan las filas de tipo 3 (`tipo3_cero`), que son las que la encabezan tras la respuesta D según `okD` del otro
equipo (no lo enlacé en Lean). Cada uno parte de la llamada que desborda, con un contador derecho alineado de cualquier longitud,
y concluye `Acaba`. Las hipótesis son los protocolos de la cadena re-tipada (`Brk`, `Q0d`, `Q2`), tomados de los
archivos del otro equipo. Solo en D hay además una hipótesis de sitio, y solo hace falta si el contador empieza por un
bloque x2.

### Falta
1. Respuestas F y C en la fase b. Una hipótesis pequeña no basta (`nace/fb_filas.py`, `nace/fb_filas.txt`). Tras el
   token del contador, la cabeza vuelve a la cadena re-tipada y lee su fila de cabeza (tipo 2: t15 a t18):
   - token 1: acaba bien con cualquier fila;
   - token x: modo B;
   - token 2: vuelve al estado D sobre el contador, pero con filas locales nuevas delante de la cadena, así que se repite
     con otra cadena: hace falta inducción sobre la forma de la cadena, no sobre una celda;
   - contador vacío: sale del protocolo Q2 en todas las filas (es la excepción ya señalada).
   Es la misma razón que bloquea el otro camino: hace falta la forma de la cadena re-tipada fila a fila (la relectura).
2. Hipótesis de sitio: la cadena re-tipada debe aceptar unas `3^(longitud del contador derecho + 1)` llamadas. Es la
   «carrera» que el otro equipo ya señaló. Hay que demostrarla o dejarla como hipótesis explícita.
4. Los desbordamientos con el contador ya desfasado (los 3 casos impares observados).

## Qué falta para decidirla
1. La tercera parte, arriba.
2. Que en todo P2 largo la cinta izquierda sea una cadena de esas filas (visto en los 256 reales; sin demostrar). Tras
   un desbordamiento la cadena está re-tipada; hace falta la relectura (`Reread.lean` del otro equipo) para conectar
   con `ceroShape`.
3. La condición `k ≥ 4t + 2`.

## Qué es de ellos y qué es nuevo (revisado el 23 de diciembre de 2026, 04:20 UTC)
Revisado: `main` en `37669f99`, las 520 ramas y los 985 pull requests públicos de busy-beaver-explorer (código y mensajes
de commit), sus notas de archivo sobre la máquina, busycoq (ramas y pull requests), bb6-research, google-deepmind/cryptids,
y la wiki (no hay página de la máquina). **Nadie declara la máquina resuelta.**

Ya era de ellos:
- Que en los P2 largos reales el contador bajo vale `0…010`, `0` o está vacío (lo observaron en 56). El dígito bajo 0
  **no es observación nuestra**.
- Que casi todos los P2 largos (53 de 56) son un acarreo que llega a la celda desfasada, y que cada ciclo del motor hace
  3 llamadas a la izquierda y 1 a la derecha.
- Que con la cadena toda en 1 y extremo `1 0` la máquina se detiene (`halt_one_end`). Es compatible con lo nuestro:
  ahí el dígito bajo es 1.
- La reducción a un odómetro es de Google DeepMind; no decide la máquina.

No lo encontré en ningún sitio:
- `ceroShape_vuelve`: con dígito bajo 0, el P2 largo es inofensivo aunque la cadena esté llena.
- `paridad_p2` y `paridad_x`: la paridad que explica por qué ese dígito es 0.

Ellos siguen otra vía: demostrar que la cadena nunca está casi llena (`lean/FarEnd.lean`, «budget for the long P2s»).

Sin revisar: Discord, y el texto de los issues y de los comentarios en pull requests, a los que no tengo acceso.

## Cuarta parte: la relectura por filas (23 dic)

**Modelo (`relectura/filas.py`).** La cadena re-tipada es una cadena de tablas del otro equipo (`pencs rows`, `PWF`,
fila de cabeza de tipo t). Responde a las llamadas con su protocolo `QT t`. Si la máquina lee sus celdas fuera de
protocolo, se desdobla su fila de cabeza en todas las filas de tipo t. Esto supone que hay capacidad (`capOK`) y que no
se llega al extremo lejano. Ambas son hipótesis.

**Calculado:**
1. El frente que deja el transitorio delante de la cadena se pliega exactamente en filas de la tabla, formando una
   cadena de tipo 0 (`cierre_q0.txt`). Por ejemplo, `0 0` delante de una cadena de tipo 3 es la fila `t2 false`.
2. Contador derecho alineado (`trans_alineado.txt`): **los 9 casos cierran**, también F/C-b, que con el modelo de
   celdas no cerraba. Toda hoja es motor en marcha o modo B, con una cadena de tipo 0 detrás. No hay altos.
3. Contador ya desfasado, con un desfase en cualquier región (`trans_desfasado.txt`). Hay 5.112 hojas buenas, 4 ramas
   sin acotar (tope) y **3 altos**, todos en el mismo caso: respuesta D, fase c, y el desfase `1110` pegado a la palabra
   del motor. Las 4 ramas sin acotar eran la cabeza dentro de una llamada derecha que acarrea por dígitos 2 y bloques.
   Con la regla `RQ` (el resto del contador está alineado y devuelve la llamada en A o D, lema `rs_llama`, demostrado)
   **ya no queda ninguna** (`desf2.py`, `trans_desfasado2.txt`): 143 motor, 6 modo B, 3 altos, los mismos.
   **Corrección (24 dic):** esas 6 hojas en modo B no son seguras. `modoB` solo está demostrado para un contador
   alineado, y en esas hojas el desfase todavía no se ha leído. Al dejar correr el modo B (`desf3.py`,
   `trans_desfasado3.txt`, enumeración hasta 6 tokens) aparecen 296 altos más. Todos están en el caso D-c y siguen la
   misma regla: el barrido en B cruza dígitos 0 y bloques x sin tocarlos y se detiene en el primer `1110`. Un 1 o un
   2 delante lo evita. Para cada d ≤ 5 y cada fila de cabeza (`t6f`, `t6t`, `t7`) se detienen exactamente los 2^d
   prefijos de 0 y x. En d = 6 la enumeración se corta por el tope.
   **Demostrado para toda longitud** (`lean/MarBarrido.lean`; axiomas `propext`, `Quot.sound`). En estado B con
   `1 0 0` a la izquierda, el barrido cruza un dígito 0 (`pasa0`, 7 pasos) o un bloque (`pasax`, 4 pasos) y vuelve
   a la misma forma (`barrido`, por inducción). Sobre `1110` se detiene en 2 pasos (`para_1110`). Juntos dan
   `alto_tras_ceros`. Lo que sigue calculado y sin demostrar es que el caso D-c llega a esa forma: eso sale del
   árbol de `desf3.py`.
4. **Ese alto es real** (`alto_concreto.txt`): la cinta `10 (1010)^k | 1 [D] 010 1110 …` se detiene para todo k
   probado (1 a 8) y cualquier contador detrás. Es el `halt_one_end` del otro equipo, ahora localizado. Sale de una
   región `0110` (P2 largo) que recibe una llamada y pasa a `1110`, seguida de un desbordamiento con respuesta D.

**Demostrado (`lean/MarSitio.lean`):** `sitio_de_cap`, `sitio_D`, `nace_Da_cap`, `nace_Db_cap`. En la respuesta D, la
hipótesis de sitio es exactamente la capacidad de la cadena de tablas con `t2 false` delante.

**Búsquedas de altos (calculado; no encuentran ninguno).** Parten de cintas bien formadas: cadena de filas Q0 con
`k ≥ 4t+2` y contador alineado.
- Exhaustiva pequeña (`busca_altos.c`): 0 altos.
- Al azar: 384.000 arranques, 0 altos.
- Dirigida a P2 largos impares (`busca_dirigida.c`): 411.000 arranques, 119.600 de ellos con P2 impar, 0 altos.
- Dirigida a acercar una ventana impar al siguiente desbordamiento (`busca_fraccion.c`): la mejor ventana impar llegó
  al 92,5 % del camino entre dos desbordamientos, nunca al desbordamiento mismo.

**Qué deja esto (corregido el 24 dic).** En el modelo por filas, y salvo las hipótesis de capacidad, la máquina se
detiene **si y solo si** hay un desbordamiento con respuesta D en la fase c mientras el contador derecho lee
`(0 | x)* 1110`. Es decir, ceros y bloques, y después el desfase `1110`. El barrido está demostrado para toda longitud
(`MarBarrido`); que el caso D-c entre en él está calculado en el modelo por filas. Antes este README decía «`1110` pegado a la palabra»; eso era incorrecto.

### Los desfases pegados viven poco (23 dic)

**Demostrado (`lean/MarDesfase.lean`; sin `sorry`; `rs_10110_0` usa `propext` y `Quot.sound`, el resto ningún axioma).**
La llamada derecha del motor entra en la región que sigue a la palabra. Si esa región es un desfase, la llamada vuelve
en A y la deja así:

| Desfase pegado | Tras una llamada derecha | Lema |
| --- | --- | --- |
| `0110` | `1110` | `rs_0110` |
| `1110` | bloque alineado `1010` | `rs_1110` |
| `0010` | bloque alineado `1010` | `rs_0010` |
| `10110` + dígito 0 | dos bloques (si el contador que sigue cumple `RQ`) | `rs_10110_0` |
| `10110` + dígito 1 | dos bloques | `rs_10110_1` |
| `10110` + dígito 2 | bloque, dígito 2, resto `0`: el desfase se aleja dos regiones | `rs_10110_2` |
| `10110` + bloque | bloque, dígito 2, resto `10`: el desfase se aleja dos regiones | `rs_10110_x` |

**Lo que se dedujo de la tabla era incorrecto (corregido el 24 dic).** El 23 dic este README sacaba de la tabla que
el alto exigía dos desbordamientos separados por a lo sumo una llamada derecha. Partía de que solo un `1110` pegado
puede llevar al alto, y eso es falso (ver el punto 3). Lo que sí sigue en pie, como inferencia:
- un `1110` nace cuando un acarreo llega a un `0110`; ese acarreo deja en 0 los dígitos 2 que cruza, así que el
  contador queda como `0…0 1110`, que es el patrón del alto;
- la llamada derecha siguiente pone un 1 en el primer dígito y el patrón desaparece.

Así que el alto exige un desbordamiento D-c **en el ciclo que sigue** a un acarreo largo que llega a un `0110` impar.
Es la misma reducción que el otro equipo ya tiene: una ventana P2 larga cuyo +3 atraviesa toda la cadena
(`LongP2.lean`, `Chain.lean`). No es nueva. La tabla de arriba sigue demostrada.

**Observado (`relectura/medidas/`, máquina real; no es demostración).**
- Desde la cinta en blanco (`desde_blanco.c`, 3·10⁹ pasos, 16 desbordamientos): entre dos desbordamientos hubo al menos
  12 llamadas derechas, y la cifra crece. Por ejemplo, 12, 45, 172, 683… hasta 8,4 millones. El tramo alto `k` pasa
  de 5 a 23.
- En 31.000 desbordamientos desde cintas al azar con `k` entre 2 y 13 (`separacion.c`), el mínimo de ciclos del motor
  hasta el siguiente desbordamiento es de 1,0 a 1,4 veces 2^(k−1). Con `k` = 0 o 1 baja a 1 ciclo, pero esas cintas no
  aparecen desde la cinta en blanco tras el arranque (allí `k` ≥ 5).
- Transiciones del contador en 10.500 desbordamientos (`transiciones.c`): casi siempre se pasa de alineado a alineado
  o a un desfase nuevo. De desfase a desfase solo hubo 8 casos, y ningún alto.

Las medidas de separación entre desbordamientos siguen siendo ciertas, pero ya no deciden nada: el acarreo largo no
tiene por qué ocurrir justo después de un desbordamiento.

**Sigue sin decidir.** Lo que falta es el lema abierto del otro equipo: el +3 de un P2 largo nunca atraviesa toda la
cadena.

## Quinta parte: el extremo del motor (24 dic; observado, no demostrado)

> **Corrección del 24 dic (octava parte).** En los contextos reales de la máquina (con bloques), la regla no se
> cumple: con la lectura desde el hub, en 41 de 66 pares en que la predicción es prefijo; con el punto de lectura
> del otro equipo, en 67 de 263. **No vale para la máquina real.** Solo describía nuestras cintas al azar, que pierden
> los bloques.

**Contexto (del otro equipo, README del 23 dic).** Entre un desbordamiento y el siguiente, la cadena se predice con
`casc`, el llenado hasta la capacidad y la relectura. Los cambios que la predicción no explica están en el extremo del
motor, donde el transitorio pasa palabras del contador derecho a la cadena. Les falta la regla de cuántas palabras
pasan y con cuántos bloques. En su registro, 124 de 459 pares son exactos: «la cadena predicha más un dígito»
(`front.py`).

**Observado (`relectura/motor/`).** Con sus funciones (`casc.py` y `refill.py` del commit `050be45`, solo lectura) se
predijo la cadena siguiente en 1.309 pares de desbordamientos de nuestras propias corridas, y se comparó con la real.
Las corridas son: desde la cinta en blanco, desde cadenas al azar y desde cuatro palabras reales suyas con k = 4t+2.
En **1.308 de 1.309** la cadena real es la predicha seguida de d dígitos 1 en el extremo del motor, con:
- d = 2 + j, si el primer token del contador tras la palabra es un dígito 0 o 1 seguido de j bloques x2;
- d = 1, si es un dígito 2 o un bloque x2.

El par que no cumple es el primero desde la cinta en blanco, con el contador vacío.

**Por qué no alcanza.**
- Ninguno de los 1.309 pares tiene bloques en la cadena predicha, y todos son de tipo `brkD`. En nuestras cintas los
  bloques desaparecen en el primer desbordamiento, o la cadena no se lee como filas Q0 (1.057 pares descartados).
- Sus 114 casos «más largo que la cadena siguiente» y los desplazamientos del motor hacia la izquierda no aparecen
  aquí. La regla no los cubre.
- Lo que necesitan es justamente de dónde salen los bloques. Para eso hacen falta los contextos reales de sus
  desbordamientos, que salen de su corrida acelerada (`preov_5.4e279.txt`, no está en su repositorio).
- Un primer intento de medirlo con sus cadenas y contadores al azar, por la posición del motor, no sirvió: la medida de
  la celda del motor salió inconsistente.

Son dos enfoques que se quedan cortos por la misma razón. Esta línea queda aquí, como resultado parcial.

Reproducir: `python3 -I relectura/motor/regla_motor.py RUTA/busy-beaver-explorer relectura/motor/volcados/*.txt.gz`
(salida guardada en `regla_motor.txt`; los volcados salen de `dump.c`, `dump2.c` y `dump3.c`).

## Sexta parte: contextos reales antes de cada desbordamiento (24 dic; calculado)

**Para qué.** La regla del extremo del motor y el origen de los bloques necesitan la cinta completa (la cadena y el
contador derecho) en el último inicio de motor antes de cada desbordamiento. El otro equipo no publica ese registro:
sus cadenas (`events_5.4e279.txt`) se leen en la cabeza del acarreo final, y las últimas filas están a medio acarrear.

**Cómo (`contextos/`).**
- Se corre su acelerador (`py/blockjump`, commit `2b97824` de su main, solo lectura, copiado a un directorio
  aparte) con un cambio pequeño, `run_pre.patch`. Antes de aplicar cada salto, se repite el mismo salto con 200
  llamadas al hub menos y se imprime esa cinta (línea `P`).
- Ese salto es el mismo cálculo exacto con un objetivo menor; el salto original no cambia.
- `dumpP.c` simula desde cada línea `P` hasta que se mueve el extremo izquierdo (el desbordamiento). Toma como motor
  la celda con más visitas en estado C, guarda la cinta en la última visita en C a esa celda con un 1 a su izquierda e
  imprime `0 i pre right`, en el mismo formato que `relectura/motor/dump.c`.

**Comprobado.**
- Las 12 líneas `P` anteriores a 10^10 pasos son idénticas, en cinta, cabeza, estado y número de E1, a la simulación
  directa con su `c/tapeat.c`.
- En los 83 desbordamientos que coinciden con su registro (nuestro índice es el suyo + 9), la racha superior es igual
  y su cadena coincide con la nuestra salvo en las últimas 0 a 4 palabras junto al motor. Nunca es más larga que la
  nuestra. *La explicación que se dio aquí («su lectura está a medio acarreo») era errónea: es otro punto de lectura,
  igual de válido (octava parte).*

**Primer uso (observado; ver la octava parte).** Con estos contextos, la regla de la quinta parte se cumple con palabras de motor 010 y 000
en la mayoría de los pares, pero no en todos. Falla siempre con la palabra 100, que no salió en nuestras cintas al
azar, y ahí el transitorio escribe bloques T. Se analiza en la fase 2 del plan.

Datos: `P_lineas.txt.gz` (las líneas `P`) y `contextos.txt.gz` (la salida de `dumpP`), de la corrida desde la cinta
en blanco, se amplía mientras corre; en este commit, 403 desbordamientos (hasta 3,195·10^241 pasos).

## Séptima parte: de dónde salen los bloques (24 dic; fase 2, en curso; observado)

> **Matizado en la octava parte.** Las cifras de abajo usan la lectura desde el hub, que es válida (casc acierta desde
> ahí) pero no es la única. Con el punto del otro equipo, t llega a 25 en 486 desbordamientos, y la rigidez desde el
> motor se mantiene.

Con los contextos reales de la sexta parte (los primeros 262 desbordamientos, hasta el 270):

- **El número de bloques no crece con k.** t (bloques `110` en la cadena) vale como mucho 17, mientras la racha
  superior crece con el índice (k = 323 en el desbordamiento 270) y la parte media también (214 filas allí).
- **Medida desde el extremo del motor, la estructura es casi rígida.** De un desbordamiento al siguiente, las
  distancias de los bloques al motor (en filas) se desplazan casi todas lo mismo: lo que añade el transitorio, 0 a 5
  filas. Los cambios de verdad son tres:
  - un par de bloques pegados (TT) desaparece y deja un dígito;
  - un bloque se corre una fila;
  - el transitorio escribe bloques nuevos en las últimas filas (sobre todo con la palabra de motor 100).
  `contextos/dinam.py` lo tabula.
- **El transitorio no es local.** Desde la cinta del desbordamiento se cambian al azar los tokens del contador
  derecho a partir del token J. Se simulan 400.000 pasos y se compara la estructura de la cadena en el último inicio
  de motor (`contextos/localidad.c`, desbordamientos 30 a 41, 20 variantes por J).
  - Con J = 1 a 8 la estructura cambia a menudo.
  - Con J = 12, en el desbordamiento 41 cambia en las 20 variantes.
  - Desde J = 24 no cambia en ninguna.
  - Así que los bloques que escribe dependen de hasta 12 a 16 tokens del contador, no solo del primero. Encaja con lo
    que describe el otro equipo (README, «The transient»): un desfase que recorre el contador derecho.
  - Salida: `contextos/localidad_30_41.txt`. Repetida tras la revisión (octava parte) comparando solo la
    estructura de bloques, sin la posición del motor: el mismo resultado (J = 12, desbordamiento 41: cambia en 19 de
    20 variantes; desde J = 24, nunca). La lectura desde el hub es válida (`casc` acierta desde ahí).

**Consecuencia para el plan.** La regla del extremo del motor no es una función de una ventana corta. Por eso la
fase 2 tal como estaba planteada (una regla finita, enumerable y demostrable caso por caso) no cierra. Lo que sí
sugieren los datos es una cota: t acotado mientras k crece. Eso es la fase 3, y no necesita conocer la regla.

## Octava parte: revisión del conteo de bloques (24 dic; calculado)

**La discrepancia.** En su desbordamiento 13 el otro equipo cuenta 5 bloques y un margen k − 4t − 2 = 3. Nuestros
contextos daban 6 bloques allí, y un margen mínimo de −9.

**Qué se hizo.**
- Se corrió su propio código (`py/transient/casc.py run`, sin cambios salvo una línea que imprime cada
  desbordamiento: `contextos/casc_rev.patch`; resumen en `contextos/casc_run_nuestras_cintas.txt`) sobre nuestras líneas de fin de salto (`contextos/T_lineas.txt.gz`, el mismo formato que su
  `preov`).
- Da exactamente su resumen: margen mínimo 3 en el desbordamiento 13, con k = 25 y 5 bloques, y las mismas cadenas
  que su `events_5.4e279.txt` en 57 de 58 (en la otra, la de `events` es un prefijo). Las cintas son las mismas; lo distinto es el instante que cada uno toma como inicio
  de motor.

**La causa (calculada; `contextos/caminata.py`).**
- Nuestro `dumpP` tomaba la última visita en C a la celda más visitada, que es el hub de su acelerador.
- En 38 de 58 desbordamientos, la llamada Q0 empieza entre 11 y 123 celdas a la izquierda y más tarde. En los dos casos
  trazados, desde ahí la cabeza camina a la izquierda en estado C, de 2 en 2 celdas, a lo largo de esa distancia, y
  solo entonces empieza la llamada en protocolo Q0 que atraviesa la cadena hasta el extremo lejano.
  Ejemplo: en su desbordamiento 1 la caminata pasa por 54, 52, …, 44 y la llamada empieza en 43.
- Su criterio (`find_start`) toma ese inicio, y su `casc` coincide celda a celda con la máquina desde ahí.
- Se pensó primero que las celdas de la caminata no eran filas de la cadena y que nuestro conteo estaba mal. **No es
  así:** el apartado siguiente muestra que `casc` acierta también desde el hub, así que las dos lecturas son válidas.
  Difieren en el punto de lectura, no en la corrección.
- **Su margen (3) es correcto para su punto. El nuestro (−9) es correcto para el hub.**

**Rehecho con su criterio (`contextos/contexto_suyo.py`, que usa su `find_start`).** Son 486 desbordamientos, de
los que 8 no tienen inicio de motor:
- margen mínimo k − 4t − 2 = 3, en su desbordamiento 13 (como ellos);
- t llega a 25 (k = 575 en nuestro desbordamiento 502);
- de un desbordamiento al siguiente, t cambia entre −5 y +8: 176 veces 0, 147 veces ±1, 92 veces ±2;
- medida desde el motor, la estructura sigue siendo rígida: las distancias de los bloques se desplazan juntas lo
  que añade el transitorio;
- la regla de la quinta parte no se cumple (de 479 pares, en 216 la predicción no es prefijo; de los 263 restantes, se cumple en 67).

**El punto de lectura no es único (calculado; `contextos/puntos_de_lectura.py`).**
- Desde la foto en la última visita al hub hasta que se mueve el extremo izquierdo, hay varios puntos que pasan el
  criterio de `find_start` (en C, palabra de motor, izquierda bien formada, derecha legible). Se tomaron hasta 16
  por desbordamiento.
- Desde cada uno se leyó la cadena Q0, se calculó su `casc` y se comprobó contra la máquina con el mismo código que
  su `run_mode`.
- **En los 494 desbordamientos, `casc` coincide con la máquina desde todos los puntos**: todas esas lecturas son
  válidas. Cambia t y a veces también k: en nuestros desbordamientos 10, 13 y 30 la racha superior difiere en 1 o 2
  dígitos entre puntos (14/15, 17/18 y 43/44/45). *Antes decía «la misma k»; era incorrecto.*
- Lo que cambia es el margen k − 4t − 2:
  - desde el hub, es negativo en 4 desbordamientos (nuestros 20, 22, 24 y 27; suyos 11, 13, 15 y 18; el peor, −9);
  - desde su punto, el mínimo es 3;
  - desde el mejor punto de cada desbordamiento, el mínimo es 13. Sin verificar: si cada uno de esos puntos sirve
    como inicio de la llamada que desborda en una demostración (algunos están dentro del acarreo final).
- Su punto es el primero que aparece después de donde se detuvo el salto del acelerador. Por eso su «k ≥ 4t + 2 en
  los 464 desbordamientos» depende de dónde se detuvieron los saltos. Desde el hub no se cumple en 4 de ellos.
- Para una demostración por `ovf_long` hay que fijar el punto, probar que la llamada llega a él y tratar las filas
  entre el hub y ese punto. Ahí están los bloques que el transitorio escribió hace poco.

Datos: `contextos/puntos_de_lectura.txt.gz`: por desbordamiento, (paso, celda respecto al hub, k, t, margen,
resultado de casc, coincide).

Datos: `contextos/contextos_inicio_real.txt.gz`.

## Novena parte: holgura por densidad (24 dic; fase 3)

Cada paso se escribió antes de calcular, con sus pruebas previas (`holgura/ESPECIFICACION.md`).

### Demostrado (`lean/MarHolgura.lean`; axiomas `propext`, `Classical.choice`, `Quot.sound`; sin `sorry`)
Se construye sobre `Room.lean` y `Ovf.lean` del otro equipo. Su `casc_room` pide `k ≥ 4·t + 2`, porque cobra 4 bits
por bloque y no cuenta lo que gana cada dígito. Aquí se define, desde el extremo lejano:

- `ex k rs`: empieza en k; suma 1 por dígito, salvo el dígito que va justo delante de un bloque; resta 4 por bloque;
- `denso k rs`: k ≥ 2 y `ex ≥ 6` justo antes de cada bloque (solo cuenta lo que hay detrás de él).

Resultados:
- **`casc_densa`**: si la cadena es densa, `casc` da resultado y la cadena re-tipada admite 2^ex − 1 llamadas.
- **`ovf_densa`**: el desbordamiento de una cadena densa, como `ovf_long`, pero sin pedir que la racha superior sea larga.
- **`denso_de_largo`**: la condición del otro equipo implica la densidad.

La pieza nueva es `step_t0_gana`. Detrás de una respuesta D o absorbida, un dígito duplica la holgura, y su
`step_t0_room` no lo usaba. Su README lo deja abierto (punto 2: «a prefix-density hypothesis may replace
`k ≥ 4t + 2`»). Revisado su main en `a2d812c`: no hay cambios en esta máquina desde `2b97824`. Las ramas y los pull
requests no se revisaron en esta pasada.

### Calculado (`holgura/densidad.py`, salida `densidad.txt`)
- 200.000 cadenas al azar: 57.235 densas, de ellas 33.515 cumplen también `k ≥ 4t + 2`. Hay 0 en que `casc` falle o
  la capacidad sea menor que 2^ex − 1. Esto es una prueba de la implementación; el teorema es el de Lean.
- Control negativo: cobrando 1 bit por bloque aparecen 1.206 contraejemplos, así que la prueba sí detecta fallos.
- En la máquina real:
  - desde el punto del otro equipo, sus 486 desbordamientos son densos; el margen mínimo pasa de 3 a 9;
  - desde el hub, 402 de 403 son densos, y quedan 4 con `k − 4t − 2` negativo.

### Calculado: un contador adverso (`holgura/elige.c`, `adversario.py`)
**Pregunta.** ¿Basta la estructura de la cadena, con un contador derecho cualquiera, para que la holgura se conserve?

**Método.** En cada desbordamiento se cambian los primeros 30 tokens del contador por otros al azar (300 o 400
variantes). Se elige la peor variante y su acelerador lleva esa cinta al desbordamiento siguiente.

**Pruebas previas.**
- Sin cambios, cada paso da exactamente el contexto real siguiente (10 de 10, desbordamientos 41 a 46 y 101 a 105).
- La detección de altos coincide con un simulador aparte en 250 cintas, 18 de ellas con alto.

**Resultados.**
- Si el adversario minimiza `ex`, añade 4 o 5 bloques por desbordamiento mientras k crece 1. La densidad se rompe en
  2 o 3 desbordamientos (`adversario_ex_*.txt`).
- Aun así, `casc` da resultado en todas las cadenas que deja: 26 de 26, casi todas absorbidas
  (`casc_fotos.txt`, `fotos_adversario_*.txt`).
- φ = (dígitos) − log2(3)·(bloques) no baja nunca en las 16 corridas guardadas (`adversario_*.txt`), aunque a veces
  se queda igual, ni cuando el adversario minimiza φ, el mínimo de φ por bloque o d − c·t con c de 2 a 3,5. *Antes
  decía «crece en cada desbordamiento»; no es así siempre.*
- No hubo ningún alto.
- Sin explicar: en una corrida las 300 variantes salieron ilegibles en el sexto paso.

**Qué deja.** Cobrar 4 bits por bloque es demasiado: con un contador adverso, ni `k ≥ 4t + 2` ni la densidad se
conservan. Sin embargo, `casc` sigue dando resultado. Lo observado apunta a un coste real de unos log2(3) bits por
bloque (un multiplicador divide las llamadas entre 3). Eso es la décima parte.

## Décima parte: holgura fina y la carrera (24 dic; fase 3)

### Demostrado (`lean/MarFina.lean`, `lean/MarFinaP2.lean`; axiomas `propext`, `Classical.choice`, `Quot.sound`)
- `hol k rs` cuenta la holgura en llamadas desde el extremo lejano: empieza en 2^k − 1, un dígito la lleva a 2h + 1 y
  un bloque a (h − 2)/3. `fina k rs` pide k ≥ 1 y h ≥ 2 antes de cada bloque.
- **`casc_fina`**: si la cadena es fina, `casc` da resultado y la cadena re-tipada admite `hol` llamadas (6·hol + 5
  tras una ruptura F o C).
  - Lo que lo permite es guardar más tras F o C: el dígito siguiente se vuelve multiplicador y las gasta.
  - Cada bloque cuesta log2(3) bits y no 4.
  - En Lean está que la condición `k ≥ 4t + 2` de ellos implica la densidad (`denso_de_largo`).
  - Que la densidad implica la condición fina solo está comprobado, en 150.000 cadenas al azar.
- **`finaShape_vuelve`**: un P2 largo sobre una cadena fina con `hol ≥ 3` es inofensivo, salvo que la cadena desborde
  con D en la primera llamada (`casc = (0, D)`).
- **`finaShape_cero`**: con un dígito 0 debajo de los bloques, ese caso no ocurre.
- **`halts_needs_p2_no_fina`**: si la máquina se detiene, pasa por un P2 largo cuya cinta izquierda no es una
  cadena que absorba el +3 (`chainShape` de ellos), ni una cadena fina que resista la primera llamada.

Así que, para cadenas bien formadas, **la condición de sitio deja de ser un obstáculo**. Lo que queda es exactamente
`casc = (0, D)`: que el P2 largo llegue con la cadena llena del todo y dígito bajo 1.

### Calculado
- `fina.py` (`fina.txt`):
  - 150.000 cadenas al azar: 83.307 finas, 0 contraejemplos;
  - control negativo (bloque (h + 3)/3): 7.321 contraejemplos;
  - las 403 + 486 cadenas reales y las 26 que deja el adversario son finas, con al menos 14 bits de holgura antes
    de cada bloque.
- `phi_real.py` (`phi_real.txt`):
  - desde el hub, φ no baja en ninguno de los 402 pares de desbordamientos reales, y sube 1,94 de media;
  - desde el punto del otro equipo baja en 98 de 479 (hasta −22,7). Leído desde el hub sí es monótono.
- `carrera.py` (`carrera.txt`).
  - `modoB` (tercera parte) pide 3^(n+1) llamadas, con n la longitud del contador derecho. Desde el hub, n + 1 supera
    φ/log2(3) en 337 de 403 desbordamientos: **cobrar el contador entero no cabe**.
  - El prefijo `(0 | x)*` que cruza el barrido mide como mucho 10 fichas, con un margen mínimo de 6,5 fichas.

### La carrera (calculado; `nacen.c`, `nacen.txt`, `pendientes.py`, `pendientes.txt`)
Sea un contador derecho alineado al desbordar que empieza por `0^J`. Entonces el desfase nace J fichas adentro, y el
P2 largo que lo resuelve llega unos 3^J pasos después:
- con J = 12, a los 545.643 pasos;
- con 16 ceros, sigue pendiente a 1,5·10^9 pasos.
Así que el tiempo que separa el desbordamiento del P2 largo **no es pequeño** frente a la capacidad (unas 2^φ llamadas):
depende de cuántos ceros tenga el contador. La hipótesis «los P2 largos llegan pronto» queda refutada para contadores
arbitrarios. En la máquina real el prefijo es corto (10 como mucho), y eso no está demostrado.

### Búsqueda dirigida de altos (calculado; `alto_dirigido.c`, `alto_dirigido.txt`)
- **Método.** Cadena bien formada pequeña (k de 2 a 9), contador alineado con un prefijo de ceros del tamaño de la
  capacidad y hasta 5 desbordamientos.
- **Resultado.** 60.000 arranques: 1 P2 impar y 0 altos.
- **Controles (`prueba_detector.py`):**
  - igual que un simulador aparte en 300 cintas;
  - detecta la ventana impar conocida y no su variante con dígito 0;
  - reproduce el alto conocido en los pasos 34, 58 y 118.
- Los controles encontraron dos fallos en el programa antes de dar resultados: el detector miraba una celda
  desplazada, y el estado inicial se tomaba mal. Las cifras de arriba son las de después de corregirlos.

**Qué deja.** El P2 impar necesita que el contador ya venga desfasado al desbordar (segunda parte). Un prefijo largo
de ceros alarga la vida del desfase hasta el desbordamiento siguiente, y aun así casi no produce P2 impares. Lo
abierto es la conjunción de tres cosas:
1. un desfase vivo al desbordar;
2. dígito bajo 1;
3. la cadena llena del todo (`casc = (0, D)`).
`halts_needs_p2_no_fina` reduce el alto a esa conjunción. Nadie la ha descartado, ni nosotros ni el otro equipo.

## Undécima parte: por qué se para aquí (24 dic; fase 4)

**Hecho (Lean, décima parte).** Para cadenas bien formadas, el alto exige un P2 largo con la cadena llena del todo,
dígito bajo 1 y respuesta D en la primera llamada.

**Hecho (Lean, segunda parte).** Si el contador derecho está alineado al desbordar, la paridad es par y el dígito bajo
es 0. El dígito bajo 1 exige que un desfase siga vivo de un desbordamiento al siguiente.

**Calculado (décima parte, «la carrera»).** Un desfase a d fichas de profundidad tarda unas 3^d llamadas en
resolverse. Para que coincida con la cadena llena hace falta 3^(d+1) ≳ 2^φ. En la máquina real d ≤ 10 desde el hub
(`carrera.txt`), con un margen mínimo de 6,5 fichas en el desbordamiento 9, y φ crece unos 2 bits por
desbordamiento.

**Del otro equipo (su README, «What this changes in the open lemma», commit `050be45` y siguientes).** Llegan al
mismo punto: «3 × 3^d is less than the calls the reset chain can take. This has to hold for every overflow… it
rests on d being small there» (d ≤ 17 en su registro).

**Inferencia, no verificada.** d depende de los dígitos bajos del contador derecho en el momento del desbordamiento.
En el primer régimen ese contador es n en base 3 biyectiva, con 3n ≈ 2^k (su README, «The right side is n in
bijective base 3»). Acotar d es entonces una pregunta sobre los dígitos en base 3 de números cercanos a 2^k/3, el
tipo de problema de la conjetura ternaria de Erdős (problema 406, ver la página «Cryptids» de la wiki de bbchallenge).
- La máquina no está en esa página.
- Fuera del primer régimen las palabras cambian y no hay forma cerrada (lo dice el otro equipo). No sabemos si
  la pregunta sigue siendo de ese tipo o si la estructura del transitorio la vuelve más fácil.

**Dos enfoques, la misma razón.**
- La regla del extremo del motor (fases 1 y 2) falló porque los bloques que escribe el transitorio dependen de 12 a
  16 fichas del contador derecho.
- El invariante global (fases 3 y 4) se para porque el tiempo hasta el P2 depende del prefijo de ceros de ese mismo
  contador.

Las dos fallan porque los dígitos del contador derecho en cada desbordamiento no están controlados por nada que
hayamos demostrado. Según las reglas del traspaso, aquí se para y se consulta a MAR.

## Verificar desde cero
```
LEAN=/ruta/a/lean-4.34.0/bin/lean bb6/p2largo/verificar.sh /ruta/a/busy-beaver-explorer
```
El script trabaja en un directorio temporal nuevo:
- extrae del repositorio del otro equipo (commit `050be45`) la biblioteca y los archivos de la máquina;
- comprueba que los generadores reproducen `MarVentana.lean` y `MarNaceReglas.lean` byte a byte;
- comprueba que no hay `sorry`, `admit`, `axiom`, `native_decide` ni similares;
- compila todo sin caché;
- exige que los 42 resultados principales (`lean/Axiomas.lean`) usen solo `propext`, `Classical.choice` y `Quot.sound`;
- repite los cálculos exhaustivos y los compara con los guardados;
- repite el análisis de la regla del extremo del motor sobre los volcados guardados;
- repite las pruebas de la holgura (densidad, fina, φ, carrera) y `casc` sobre las fotos guardadas;
- compila los programas de búsqueda y repite sus controles contra un simulador aparte.

Resultado (24 dic 2026, clon limpio de esta rama, commit `5bf0505`): **todo OK**, con 42 resultados en Lean, los
cálculos reproducidos y los controles de los programas de búsqueda. Tarda unos 2 minutos. El verificador
falla, como debe, si se le añade un `sorry` o un `axiom`.

## Resumen de esta parte (cerrada)
- **Demostrado:** el transitorio tras un desbordamiento con el contador derecho alineado, en 7 de 9 casos, deja el motor
  en marcha y la derecha alineada o con un desfase de paridad par. Las hipótesis explícitas son:
  - los protocolos de la cadena re-tipada;
  - en D, una hipótesis de sitio;
  - en D-c, que la cadena devuelta empiece por 0.
- **No demostrado:** los casos F y C en la fase b, porque necesitan la forma de la cadena re-tipada (la relectura). No
  está demostrado que las hipótesis se cumplan en la máquina real. **La máquina no queda decidida.**

## Reproducir
`gen_ventana.py cabecera.lean MarVentana.lean` genera el primer archivo. Se copian los `.lean` a la carpeta
`lean/` de la máquina y se compilan en el orden MarVentana, MarParidad, MarSuma, MarNaceReglas, MarNace, MarXs, MarCompone, MarSitio, MarDesfase, MarBarrido, MarHolgura, MarFina, MarFinaP2, después de `Room.lean` y `Engine.lean` (o se usa `verificar.sh`, arriba). Los `.py` esperan los archivos de P2 que escribe
`p2_formas.c` (`forma.py ARCHIVO`); `excursion.py` y `patron.py` leen `pl.txt`, la lista de cintas izquierdas con su cuenta.
Las medidas de `relectura/medidas/` se compilan con `gcc -O2`. Sus argumentos:
- `transiciones N PASOS SEMILLA`;
- `separacion N PASOS SEMILLA`;
- `desde_blanco PASOS`.

Con 600 o 1.500 arranques, 1,5 millones o 600.000 pasos y las semillas 1 a 4 se obtienen las cifras de arriba. Con
3.000.000.000 de pasos se obtiene el recorrido desde la cinta en blanco.
