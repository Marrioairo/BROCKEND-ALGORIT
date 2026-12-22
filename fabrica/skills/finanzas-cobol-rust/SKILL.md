---
name: finanzas-cobol-rust
description: Trampas comprobadas y método obligatorio para dinero, intereses, redondeo, COBOL, copybooks y migraciones a Rust. Úsala siempre que aparezca COBOL o un cálculo financiero, también para preguntas, planes o consejos, porque GnuCOBOL y Rust redondean y desbordan distinto de lo que se suele recordar.
---

# Sistemas financieros, COBOL y Rust

El sistema existente es la especificación, con sus errores incluidos: alguien puede depender de ellos. Una diferencia de un centavo es un fallo hasta que el cliente diga por escrito lo contrario.

## Método
1. **Caracterizar antes de tocar.** Ejecuta el programa actual con entradas sintéticas representativas y límite, y guarda la salida exacta como referencia (golden master). Compárala byte a byte tras cada cambio.
   - **Casos elegidos, no cantidad:** los límites de cada campo, los medios centavos, el desbordamiento y unos cientos de valores repartidos. Versiona solo ese conjunto pequeño. Una pasada aleatoria mayor, si aporta, se hace una vez, dura menos de un minuto y no se guarda.
   - **Entradas inválidas** (línea corta, espacios, letras): observa unas pocas, reprodúcelas si es sencillo y si no, declara la diferencia y pregunta si pueden llegar a producción. No investigues bytes de control ni límites internos del compilador sin un motivo del negocio.
2. **Corregir** con el cambio mínimo. Busca todos los programas que usan el copybook o archivo afectado: ampliar un campo desplaza a los demás.
3. **Migrar por partes.** Una regla cada vez, en paralelo con la original, con conciliación de conteos, sumas y diferencias por registro. Se corta cuando el cliente aprueba la conciliación, y con vuelta atrás ensayada.
4. **Producción** es decisión de una persona. No ejecutes nada contra datos reales sin autorización expresa.

## Trampas comprobadas (GnuCOBOL 3.1.2, rust_decimal)
| Situación | Resultado |
|---|---|
| COBOL `COMPUTE` sin `ROUNDED`: 2,675 a V99 | 2,67 (trunca) |
| COBOL `ROUNDED`: 2,665 y −2,665 | 2,67 y −2,67 (mitad se aleja de cero) |
| Rust `round_dp(2)`: 2,665 | **2,66** (mitad al par). Para igualar a `ROUNDED`: `round_dp_with_strategy(2, MidpointAwayFromZero)`; para igualar a no redondear: `ToZero` |
| COBOL `MOVE 12345.67` a `S9(3)V99` | 345,67: pierde dígitos altos sin avisar |
| COBOL `COMPUTE` que desborda sin `ON SIZE ERROR` | También 345,67. El estándar deja el resultado indefinido y otro compilador puede diferir |
| Rust `i32::MAX + 1` en `--release` | Da la vuelta a negativo sin avisar |

Confirma compilador, dialecto y opciones del cliente: en mainframe IBM (`ARITH`, `TRUNC`, `NUMPROC`) los resultados intermedios pueden diferir de GnuCOBOL. Que pase aquí no demuestra que pase allí.

## Reglas
- Dinero nunca en `f32`/`f64`. Entero en la unidad mínima o decimal, junto con su moneda; un tipo propio que impida sumar monedas distintas.
- En Rust: `checked_*` en importes y `overflow-checks = true` en el perfil release. Sin `unwrap` en el camino de una transacción.
- El modo y el momento del redondeo son reglas de negocio: escríbelos en los criterios. Redondear por línea o en el total da resultados distintos. Al repartir, asigna el resto para que la suma cuadre.
- Datos de COBOL: `COMP-3` empaquetado, signo en el último dígito, EBCDIC frente a ASCII, registros de longitud fija, `REDEFINES` y campos con espacios donde se espera un número. Convierte en una sola frontera probada.
- Operaciones idempotentes con clave única, atómicas, y asientos que cuadran. No se edita un movimiento: se revierte con otro.
- Fechas: día hábil, zona horaria, años de dos dígitos, cierre de mes.
- Traza de auditoría sin datos sensibles completos.
