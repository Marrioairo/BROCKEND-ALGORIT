---
name: encargo
description: Convierte lo que pide un cliente (un correo, una llamada, una idea) en un encargo escrito con alcance, criterios de aceptación, datos, riesgo y precio por decidir. Úsalo al recibir un trabajo nuevo, antes de presupuestar o de construir nada.
argument-hint: "[lo que pide el cliente]"
---

# Encargo

Pedido: $ARGUMENTS

Escribe `docs/encargo.md` en el repositorio **privado** de ese cliente; si aún no existe, entrégalo como documento privado. Nunca en un repositorio público. Mira `ejemplo.md`, junto a esta guía, para el nivel de detalle.

```markdown
# Encargo: <qué obtiene el cliente, en una frase>

- **Tipo:** propio (lo construimos) | de equipo (solo revisamos código y arquitectura)
- **Problema:** <qué le cuesta hoy, con sus palabras> [fuente]

## Alcance
- Incluye: <…>
- No incluye: <lo que el cliente podría dar por hecho>

## Criterios de aceptación
1. Con <situación>, al <acción>, se ve <resultado>. Lo comprueba <quién> con <qué>.

## Datos
| Dato | ¿Personal o secreto? | Dónde vive | ¿Sale de ahí? ¿A quién? |

## Riesgo
- Si falla: <peor consecuencia realista>. Vuelta atrás: <cómo>.
- Código sensible: <qué partes exigen revisión independiente>

## Arquitectura
<Un programa en un servidor: dónde corre, quién lo administra, con qué sistemas del cliente habla>

## Entrega y soporte
<Qué recibe, cómo se instala, quién atiende un aviso y hasta cuándo>

## Precio
- Base: <rebanadas de trabajo y gastos externos conocidos>
- Importe: **lo decide el usuario**

## Preguntas abiertas
- [ ] <pregunta para el cliente> — cambia <qué parte del encargo>
```

- **Hecho, inferencia o hueco.** Lo que dijo el cliente lleva su fuente. Lo que deduces, márcalo «(inferencia)». Lo que falta va a Preguntas abiertas; no lo rellenes con algo verosímil.
- **Pregunta poco.** Solo lo que cambia alcance, datos, riesgo o precio, y todo junto en un mensaje para el cliente. El borrador se lo das al usuario; no lo envías tú.
- **Datos personales:** di expresamente si llegarán al proveedor de un modelo de IA. Qué ley se aplica y qué contrato hace falta lo confirma un profesional; tú solo señalas la pregunta.
- **Rechazar también es un resultado.** Si no puede comprobarse, el riesgo supera lo que se puede cubrir o el cliente ya tiene una herramienta que lo resuelve, dilo primero.

**Salida:** cada punto del alcance tiene un criterio que otra persona podría comprobar, cada dato tiene dueño y destino, y no queda abierta ninguna pregunta que cambie el alcance o el precio. El usuario da el visto bueno; hasta entonces no se construye.

Con el visto bueno: `fabrica:iniciar` en el repositorio del cliente (`--revision` si es de equipo; en `sensible`, lo que diga Riesgo), y `fabrica:ciclo` con los criterios tal cual.
