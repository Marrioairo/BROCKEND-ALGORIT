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
