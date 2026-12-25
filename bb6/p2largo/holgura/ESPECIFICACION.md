# Holgura por densidad: especificación (escrita antes de calcular)

**Qué se afirma.** Sea una cadena de filas Q0 `rs` (la primera es la más cercana al motor) delante de una racha superior
de k dígitos 1. Se define, desde el extremo lejano hacia el motor:
- `ex k [] = k`
- dígito (`t0`): `ex + 1`, salvo si la fila de detrás es un bloque; entonces `ex` no cambia
- bloque (`t1`): `ex − 4`, y se exige `ex ≥ 6` antes de restar

`denso k rs` = k ≥ 2 y la exigencia se cumple en cada bloque.

**Afirmación:** si `denso k rs`, entonces `casc rs k` da resultado y la cadena re-tipada admite 2^ex − 1 llamadas.

**Qué la refutaría:** una sola cadena densa con `casc = None` o con capacidad menor que 2^ex − 1.

**Definiciones de otros:** `casc`, `cap` son los puertos en Python del otro equipo (casc.py, refill.py, commit 050be45).

**Pruebas previas obligatorias**
1. `4·t + 2 ≤ k` implica `denso` (la condición nueva cubre la suya).
2. Control negativo: con coste 1 por bloque en vez de 4, la prueba debe encontrar contraejemplos. Si no, no detecta nada.
3. Reproducir su margen mínimo 3 (k = 25, t = 5) sobre las cadenas con su punto de lectura.

# Adversario: especificación (escrita antes de correr)

**Pregunta.** ¿Basta la estructura de la cadena, con un contador derecho cualquiera, para que la densidad se conserve?
Si un contador derecho adverso puede degradarla desbordamiento tras desbordamiento, ningún invariante que trate el
contador como arbitrario cierra la máquina: haría falta información sobre sus dígitos.

**Un paso.** Foto en el último inicio de motor en el hub antes de un desbordamiento (contextos.txt.gz). El adversario
cambia los primeros N = 30 tokens del contador tras la palabra de motor por tokens al azar de {0, 1, 2, x}; el resto
queda igual. De M variantes se elige la que deja menor `ex` en la cadena (densidad.py), leída tras 300.000 pasos.
El acelerador del otro equipo lleva esa cinta hasta la foto del desbordamiento siguiente.

**Medidas.** k, t, ex, margen mínimo y número de variantes que se detienen.

**Pruebas previas obligatorias**
1. Sin adversario (la cinta real), el paso debe dar exactamente el contexto real siguiente, en pre y right.
2. Una cinta que se sabe que se detiene debe contarse como ALTO.

**Qué contestaría cada resultado.** Si `ex` crece aun con adversario, hay esperanza de un invariante estructural. Si baja
o hay altos con k grande, no lo hay.

# Adversario 2: holgura real (escrita tras ver que el adversario 1 baja `ex`)

`ex` cobra 4 bits por bloque; el coste real de un multiplicador es log2(3). Medida: φ_j = (dígitos detrás del bloque j)
− 1,585·(bloques hasta el j incluido); φ = d − 1,585·t en el motor. El adversario minimiza φ (o el mínimo de φ_j sobre
los bloques, según la semilla), con M/2 variantes al azar y M/2 mutaciones de la mejor (cambia de 1 a 3 tokens).
**Conjetura a refutar:** por desbordamiento φ no baja de forma sostenida aunque el contador sea adverso.

# Adversario 3: ¿falla `casc` en las cadenas que deja el adversario? (escrita antes de correr)

El adversario 1 lleva `ex` a negativo. `ex` es solo una condición suficiente; lo que importa es si `casc` da resultado.
Se guarda cada foto elegida (`FOTOS=archivo`) y se pasa `casc` de ellos a su cadena (`casc_fotos.py`).
Prueba previa: en las fotos reales (`contextos.txt.gz`), `casc` nunca falla.

# Holgura fina: especificación (escrita antes de calcular)

`h` (llamadas, no bits), desde el extremo lejano: `h = 2^k − 1`; dígito `h → 2h + 1`; bloque `h → (h − 2) div 3`, y se
exige `h ≥ 2` antes de cada bloque. `fina k rs`: k ≥ 1 y esa exigencia.
**Afirmación:** si `fina`, `casc` da resultado con capacidad ≥ h (respuesta D o absorbida) o ≥ 6h + 5 (F o C).
**Refutación:** una sola cadena fina que no lo cumpla. **Pruebas previas:** (1) `denso` implica `fina`; (2) control
negativo: con el bloque `h → (h + 3) div 3` debe haber contraejemplos.

# La carrera: especificación (escrita antes de medir)

`modoB` (parte 3) pide que la cadena izquierda admita 3^(n+1) llamadas, con n = fichas del contador derecho que cruza el
barrido. Se mide en cada desbordamiento real, desde el hub: φ (bits de holgura izquierda) y
- n_total: fichas del contador derecho (0, 1, 2, x) tras la palabra de motor, hasta el final o hasta un desfase;
- n_cero: longitud del prefijo (0 | x)*, que es lo que cruza el barrido.
**Si** φ > 1,585·(n_total + 1) siempre: el invariante puede cerrar por longitudes. **Si no**, pero n_cero es pequeño: la
seguridad depende de los dígitos del contador, y ninguna cota de longitudes basta.
Prueba previa: el lector de fichas, en casos escritos a mano.

# Ventanas impares: especificación (escrita antes de correr)

El alto exige `casc = (0, D)` en un P2 largo. Arranques: cadena Q0 (k de 2 a 8, hasta 3 filas) y contador derecho
ALINEADO con prefijo (0|x)^J, J de 0 a 14, y cola al azar. En cada P2 largo de dígito bajo 1 se guarda la cinta izquierda
y se calcula con `casc` (de ellos) cuántas llamadas m le quedan y con qué respuesta.
**Si** m toma valores en todos los tamaños hasta cerca de 0, no hay obstáculo y habrá altos buscando más. **Si** hay un
hueco (m siempre lejos de 0, o congruencias), hay un invariante escondido. Previa: al menos un alto desde el
alto conocido `10 (1010)^k 1 [D] 010 1110`, y `m` comparado con la simulación.

# Los desfases nacen casi llenos: especificación (escrita antes de correr)

**Hipótesis.** Si al desbordar el contador derecho está alineado (n fichas), todos los P2 largos ocurren en un tiempo
pequeño tras el desbordamiento, comparado con la capacidad 2^φ ≈ 3^n: crecimiento de base claramente menor que 3 en n.
**Medida.** `nacen.c`: k = 34 dígitos 1 (no hay segundo desbordamiento), hasta 5 filas al azar, contador alineado de n
fichas con sesgo a prefijos 0|x. Por cada n: el mayor tiempo del último P2 largo tras el desbordamiento, y los arranques
que acaban el tiempo con un desfase todavía sin resolver (`pend`).
**Refutación.** `pend` > 0 con un tope de pasos holgado, o tiempo máximo que crece como 3^n.
**Previa.** El caso trazado a mano: `10 (1010)^9 1 | 010 x0x0x0x1 2102 1` da el P2 en el paso 157 tras el desbordamiento.

**Resultado: refutada.** Con prefijo 0^J el desfase nace a profundidad J y el P2 tarda del orden de 3^J.

# Altos dirigidos: especificación (escrita antes de correr)

Cadena bien formada pequeña (k de K1 a K2, hasta 4 filas, `fina` se comprueba después) y contador ALINEADO cuyo prefijo
de ceros es tan largo como la capacidad de la cadena (3^J ≳ 2^φ), para que el desfase siga vivo en el desbordamiento
siguiente. Se cuentan P2 impares, y altos. **Un alto** con cadena fina demuestra que ningún invariante hecho solo de
«cadena fina + contador alineado» sirve. Previa: `alto_dirigido -t` sobre el alto conocido; cada alto hallado se repite
con un simulador en Python aparte.
