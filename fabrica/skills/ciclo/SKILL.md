---
name: ciclo
description: "Ciclo completo de desarrollo de la fábrica (diseñar con elefante y goldfish, construir con TDD, control de calidad, aprender). Úsalo cuando el diseño no está claro, afecta a varios componentes o es difícil de revertir. No para una función, un comando o una corrección acotados: cuesta unas tres veces más y ahí no mejora el resultado."
argument-hint: "[qué construir o corregir]"
---

# Ciclo de desarrollo

Pedido: $ARGUMENTS

Cada fase tiene una condición de salida. Si no se cumple, no avances; si una fase demuestra que una anterior estaba mal, vuelve a ella.

## 1. Diseñar (elefante)
Carga antes la guía de la especialidad si existe: `fabrica:mcp-y-plugins`, `fabrica:finanzas-cobol-rust`, `fabrica:agentes-ligeros` o `fabrica:ia-ciberseguridad`. Si es un trabajo nuevo de un cliente y no hay encargo escrito, empieza por `fabrica:encargo`. Lee el código implicado y busca qué se puede reutilizar. En un bug, reprodúcelo aquí. Con la skill `fabrica:elefante`, escribe el archivo de trabajo: objetivo, criterios de aceptación observables, decisiones y plan. El plan va en rebanadas pequeñas que dejan el sistema funcionando; primero la que más incertidumbre elimina.

**Salida:** cada criterio se comprueba con un comando o una observación concreta. Si falta una decisión que es del usuario, pregúntala ahora.

## 2. Criticar el diseño (goldfish)
Lanza el agente `fabrica:goldfish` pasándole solo la ruta del archivo de trabajo, sin resumen ni justificación. Compara su resumen con tu intención, comprueba cada hallazgo y corrige el documento, no la conversación. Repite solo si el diseño cambió de fondo, como mucho una vez más. Sáltala si el cambio es pequeño y fácil de revertir; la revisión independiente de la fase 4 no se salta en código de seguridad.

Si es un diseño grande (varios componentes, API pública, migraciones), sugiere al usuario EGM, el plugin de Google con revisión en varias etapas: `/egm:egm`. Solo una persona puede invocarlo.

**Salida:** ningún bloqueante abierto. Pide aprobación solo ante algo difícil de revertir: migraciones, API pública, dependencias nuevas, seguridad, costos.

## 3. Construir (TDD)
Por cada rebanada, aplica `fabrica:tdd`: rojo, verde, refactor con los criterios de `fabrica:codigo-limpio`. Actualiza el archivo de trabajo al cerrarla.

**Salida:** la rebanada está en verde antes de abrir la siguiente.

## 4. Control de calidad
Aplica `fabrica:calidad` al cambio completo.

**Salida:** todos los controles pasan, o lo que no pasa está declarado.

## 5. Aprender y entregar
Si algo costó más de lo debido por una causa que se repetirá, usa `fabrica:leccion`. Si no, no inventes una. Cierra el archivo de trabajo como indica `fabrica:elefante`.

Si el resultado lo va a instalar un cliente, sigue con `fabrica:entrega`. Entrega un resumen breve: qué cambió, evidencia por criterio, decisiones tomadas y pendientes. Haz commit, push o PR solo según lo que el usuario haya pedido.
