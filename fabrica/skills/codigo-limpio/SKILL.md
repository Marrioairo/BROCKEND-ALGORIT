---
name: codigo-limpio
description: Criterios de clean code para escribir, refactorizar o revisar código legible y fácil de cambiar. Úsalo en la fase de refactor, al limpiar un módulo o cuando pidan mejorar la calidad del código.
argument-hint: "[archivo o módulo]"
---

# Código limpio

El objetivo es que quien venga después entienda y cambie el código sin miedo. Las convenciones del proyecto ganan a las preferencias de esta lista.

- **Nombres** que revelan intención y usan el vocabulario del dominio. Si necesitas un comentario para explicar un nombre, cambia el nombre.
- **Funciones** con un solo propósito y un solo nivel de abstracción. Divide cuando haya dos ideas, no por contar líneas. Un parámetro booleano que cambia lo que hace la función suele ser dos funciones.
- **Flujo plano:** resuelve los casos especiales con salidas tempranas antes que anidar.
- **Efectos visibles:** separa calcular de escribir en disco, red o estado. Que el nombre no oculte una modificación.
- **Errores** tratados donde se pueda hacer algo útil; si no, que suban con contexto. Nunca los silencies. Valida en las fronteras del sistema, no en cada función.
- **Resultados que dicen lo que les falta:** si algo no se pudo leer, interpretar o terminar, el resultado lo cuenta. "No hay nada" y "no pude mirar" son respuestas distintas.
- **Estados inválidos imposibles:** prefiere tipos y estructuras que no los permitan a comprobaciones repartidas.
- **Comentarios** para el porqué: restricciones, decisiones, trampas. El qué lo dice el código.
- **Duplicación:** une lo que cambia por la misma razón. Dos trozos parecidos que evolucionan por separado no son duplicación; una abstracción equivocada cuesta más que repetir.
- **Sin sobras:** código muerto, parámetros sin uso, capas con una sola implementación "por si acaso".

## Al refactorizar
Pruebas en verde antes de empezar, pasos pequeños, pruebas tras cada paso, y comportamiento intacto. No mezcles refactor y cambio de comportamiento en el mismo commit. Limpia lo que toca la tarea; lo demás, menciónalo.
