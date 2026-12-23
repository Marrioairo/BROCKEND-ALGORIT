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

## Qué falta para decidirla
1. **P es par al nacer el desfase**, si el contador derecho estaba alineado al desbordar. Calculado, sin demostrar.
   Es ahora la pieza central: una afirmación sobre el transitorio, sin exponenciales.
2. Los desbordamientos con contador ya desfasado: hay que tratarlos aparte. El otro equipo cuenta 464 inicios limpios de
   471 desbordamientos en la corrida real.
3. Que en todo P2 largo la cinta izquierda sea una cadena de esas filas (visto en los 256 reales; sin demostrar).
4. La condición `k ≥ 4t + 2`: en el modelo hay P2 que no la cumplen. No fallan, pero falta demostrarlo.

## Novedad
No encontré este argumento en su README, sus archivos Lean ni sus notas sobre la máquina (búsqueda por palabras).
Revisado también su commit `06e4e22` del 23 de diciembre (`lean/FarEnd.lean`, «budget for the long P2s»), que
trabaja la misma pregunta por otra vía: cuánto crece la cadena y qué poco se llena entre desbordamientos. Es
complementario: ellos acotan el llenado; aquí se ve que, con dígito bajo 0, llenarse no es peligroso.
Su resultado ayuda con el punto 3 de arriba.
No revisé la wiki, Discord ni los pull requests abiertos.

## Reproducir
`gen_ventana.py cabecera.lean MarVentana.lean` genera el primer archivo. Se copian los tres `.lean` a la carpeta
`lean/` de la máquina y se compilan en el orden MarVentana, MarParidad, MarSuma, después de `Room.lean` y `Engine.lean`. Los `.py` esperan los archivos de P2 que escribe
`p2_formas.c` (`forma.py ARCHIVO`); `excursion.py` y `patron.py` leen `pl.txt`, la lista de cintas izquierdas con su cuenta.
