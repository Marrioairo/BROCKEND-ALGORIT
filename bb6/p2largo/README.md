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

## Qué falta para decidirla
1. Que en todo P2 largo la cinta izquierda sea una cadena de esas filas (visto en los 256 reales; sin demostrar).
2. Que el dígito bajo sea 0, o que la cadena absorba. En el modelo general el dígito bajo es 1 en 8 de unos 22 400
   casos, y en esos 8 la cadena absorbía; hace falta un enunciado que cubra ambas cosas.
3. La condición `k ≥ 4t + 2`: 23 de 4 427 P2 del modelo no quedan cubiertos por ningún teorema, siempre tras un
   primer desbordamiento. No fallan, pero falta demostrarlo.
4. El origen de todo: la regla del transitorio junto al motor, que ellos también tienen abierta.

## Novedad
No encontré este argumento en su README, sus archivos Lean ni sus notas sobre la máquina (búsqueda por palabras).
Revisado también su commit `06e4e22` del 23 de diciembre (`lean/FarEnd.lean`, «budget for the long P2s»), que
trabaja la misma pregunta por otra vía: cuánto crece la cadena y qué poco se llena entre desbordamientos. Es
complementario: ellos acotan el llenado; aquí se ve que, con dígito bajo 0, llenarse no es peligroso.
Su resultado ayuda con el punto 3 de arriba.
No revisé la wiki, Discord ni los pull requests abiertos.

## Reproducir
`gen_ventana.py cabecera.lean MarVentana.lean` genera el primer archivo. Se copian los dos `.lean` a la carpeta
`lean/` de la máquina y se compilan después de `Room.lean`. Los `.py` esperan los archivos de P2 que escribe
`p2_formas.c` (`forma.py ARCHIVO`); `excursion.py` y `patron.py` leen `pl.txt`, la lista de cintas izquierdas con su cuenta.
