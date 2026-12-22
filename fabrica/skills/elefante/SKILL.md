---
name: elefante
description: Memoria del trabajo en curso y especificación para que el contexto sobreviva a compactaciones, sesiones y cambios de agente. Úsalo al empezar una tarea de varios pasos, tras cada decisión o avance importante, y al retomar o traspasar trabajo.
argument-hint: "[tarea]"
---

# Elefante: que el contexto no se pierda

Lo que solo está en la conversación se pierde. Lo que otro agente necesitaría para continuar va en `.fabrica/trabajo/<rama>.md` (cada carácter de la rama que no sea letra, número, `.`, `_` o `-` se cambia por `-`). La fábrica lo reinyecta al iniciar, al retomar y después de compactar.

```markdown
# <Objetivo en una frase>

## Estado
<Qué funciona ya, qué se está haciendo y el siguiente paso concreto>

## Criterios de aceptación
- [ ] <observable> — se comprueba con <comando u observación>

## Decisiones
- <decisión>, porque <razón>. Descartado: <alternativa y motivo>

## Plan
- [ ] <rebanada> — <verificación>

## Contexto
- <hecho no obvio, con archivo:línea; caminos que ya fallaron>

## Fuera de alcance
- <qué no se hará>
```

- **Actualiza, no acumules.** Es una foto del presente, no un diario: reescribe Estado y borra lo superado. Mantenlo por debajo de 6000 caracteres; el resto se recorta al inyectarlo.
- **Cuándo:** al cerrar una rebanada, al tomar una decisión y antes de parar.
- **Al retomar,** contrasta el archivo con el código y con git: si discrepan, manda el código y corrige el archivo.
- **Sin secretos ni datos personales:** se versiona.
- **Al terminar,** pasa las decisiones duraderas a la documentación del proyecto y borra el archivo.
