---
name: calidad
description: Control de calidad de un cambio antes de entregarlo, con evidencia por cada criterio. Úsalo antes de un commit final, un PR o una entrega, o cuando pregunten si algo está listo.
argument-hint: "[rama, PR o cambio]"
---

# Control de calidad

Cada control termina en **pasa**, **falla** o **no comprobado**, con su evidencia. "Debería funcionar" es no comprobado.

1. **Automático.** Ejecuta todo lo de `.fabrica/config.json`, más lo que CI exija y sea razonable correr aquí.
2. **Criterios.** Recorre los criterios de aceptación uno a uno y observa el resultado real, usando el programa como un usuario. Si depende de otro programa, pruébalo contra ese programa real; si no puedes, ese criterio queda no comprobado.
3. **Pruebas que detectan.** Rompe a propósito la lógica clave del cambio, comprueba que alguna prueba falla y restaura el código exacto. Si ninguna falla, falta una prueba.
4. **Diff.** Léelo entero: cambios ajenos al pedido, restos de depuración, secretos, errores silenciados, compatibilidad con datos y clientes existentes. Aplica `fabrica:codigo-limpio`.
5. **Ojos frescos.** Si toca lógica de negocio, seguridad, datos o concurrencia, lanza el agente `fabrica:revisor`. Dale solo los criterios y cómo obtener el diff; tu razonamiento lo contaminaría. Confirma cada hallazgo antes de aceptarlo. **En código de seguridad es obligatorio**, aunque el cambio sea pequeño: autenticación, permisos, secretos, criptografía o datos que pueda escribir un atacante. Si no se pudo hacer, el veredicto no es "listo". La puerta lo exige para los archivos marcados `sensible` en `.fabrica/config.json`; si tocas código de seguridad que no está en esa lista, propón añadirlo. Vale para la versión exacta que se revisó: si corriges algo, revisa la nueva.

Corrige lo que falle y repite los controles afectados. Informa con una tabla control → resultado → evidencia, y termina con un veredicto: listo, o qué falta.
