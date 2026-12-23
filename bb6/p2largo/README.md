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
   sin acotar (tope, sin decidir) y **3 altos**, todos en el mismo caso: respuesta D, fase c, y el desfase `1110`
   pegado a la palabra del motor.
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

**Qué deja esto.** La máquina se detiene **si y solo si** llega a esa configuración: una ventana P2 impar en el momento
exacto de un desbordamiento con respuesta D. Esto está calculado en el modelo por filas, salvo las 4 ramas sin acotar y
las hipótesis de capacidad. Decidirla es demostrar que esa coincidencia nunca ocurre, o encontrarla. **Sigue sin
decidir.**

## Verificar desde cero
```
LEAN=/ruta/a/lean-4.34.0/bin/lean bb6/p2largo/verificar.sh /ruta/a/busy-beaver-explorer
```
El script trabaja en un directorio temporal nuevo:
- extrae del repositorio del otro equipo (commit `050be45`) la biblioteca y los archivos de la máquina;
- comprueba que los generadores reproducen `MarVentana.lean` y `MarNaceReglas.lean` byte a byte;
- comprueba que no hay `sorry`, `admit`, `axiom`, `native_decide` ni similares;
- compila todo sin caché;
- exige que los 22 resultados principales (`lean/Axiomas.lean`) usen solo `propext`, `Classical.choice` y `Quot.sound`;
- repite los cálculos exhaustivos y los compara con los guardados.

Resultado (23 dic 2026, clon limpio de esta rama, commit `5d94c7d`): **todo OK**, con 22 resultados en Lean y la relectura reproducida. Tarda unos 90 s. El verificador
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
`lean/` de la máquina y se compilan en el orden MarVentana, MarParidad, MarSuma, MarNaceReglas, MarNace, MarXs, MarCompone, después de `Room.lean` y `Engine.lean` (o se usa `verificar.sh`, arriba). Los `.py` esperan los archivos de P2 que escribe
`p2_formas.c` (`forma.py ARCHIVO`); `excursion.py` y `patron.py` leen `pl.txt`, la lista de cintas izquierdas con su cuenta.
