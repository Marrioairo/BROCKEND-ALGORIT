---
name: ciclo
description: Ciclo completo de desarrollo de la fábrica (definir, planear, construir, verificar, revisar, aprender). Úsalo para funcionalidades nuevas, bugs no obvios, refactors o cualquier cambio que cruce varios archivos. No para ediciones triviales ni preguntas.
argument-hint: "[qué construir o corregir]"
---

# Ciclo de desarrollo

Pedido: $ARGUMENTS

Cada fase tiene una condición de salida. Si no se cumple, no avances; si una fase demuestra que una anterior estaba mal, vuelve a ella.

## 1. Definir
Lee el código implicado. Escribe el objetivo en una frase, los criterios de aceptación (observables, incluidos los casos límite relevantes) y lo que queda fuera. En un bug, reprodúcelo aquí.

**Salida:** cada criterio se puede comprobar con un comando o una observación concreta. Si falta una decisión que es del usuario, pregúntala ahora.

## 2. Planear
Divide en rebanadas verticales pequeñas: cada una deja el sistema funcionando y se verifica sola. Empieza por la que más incertidumbre elimina. Busca primero qué se puede reutilizar.

**Salida:** lista de rebanadas, cada una con su verificación. Pide aprobación solo si hay algo difícil de revertir: migraciones, API pública, dependencias nuevas, seguridad, costos.

## 3. Construir
Por cada rebanada: escribe la prueba y comprueba que falla por el motivo correcto, implementa lo mínimo, comprueba que pasa. Si algo no se puede probar automáticamente, di cómo lo comprobaste.

**Salida:** la rebanada está en verde antes de abrir la siguiente.

## 4. Verificar
Ejecuta las verificaciones completas de `.fabrica/config.json` y usa el resultado como lo haría un usuario, no solo por sus pruebas. Recorre los criterios de la fase 1 uno a uno.

**Salida:** evidencia para cada criterio.

## 5. Revisar
Lee tu diff completo. Si toca lógica de negocio, seguridad, datos o concurrencia, lanza además el agente `fabrica:revisor` con los criterios de aceptación y cómo obtener el diff, sin contarle tu razonamiento: su valor es que no comparte tus supuestos. Comprueba cada hallazgo antes de aceptarlo; corrige los reales y vuelve a la fase 4.

**Salida:** ningún hallazgo real sin resolver o sin declarar.

## 6. Aprender y entregar
Si algo costó más de lo debido por una causa que se repetirá, usa `fabrica:leccion`. Si no, no inventes una.

Entrega un resumen breve: qué cambió, evidencia por criterio, decisiones tomadas y pendientes. Haz commit, push o PR solo según lo que el usuario haya pedido.
