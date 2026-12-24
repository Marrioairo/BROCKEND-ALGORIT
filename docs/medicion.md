# ¿Trabaja mejor el agente con la fábrica?

Sí cuando el trabajo se interrumpe y sigue otro día. En tareas acotadas de una sola sesión, el resultado fue el mismo y la fábrica costó más. Con lo medido se recortó el proceso en la versión 0.8.0.

Cada corrida fue un agente nuevo, el mismo modelo y el mismo encargo, con y sin la fábrica. Un examen oculto, escrito y validado antes de empezar, puso la nota. Diciembre de 2026.

| Tarea | Sin fábrica | Fábrica 0.7.0 | Fábrica 0.8.0 |
|---|---|---|---|
| Préstamos con errores en el código (15 pruebas) | 3 de 3 perfectos · 0,54 USD | 3 de 3 perfectos · 0,60 USD (versión 0.4.0) | no medido |
| Resumen de registros que un atacante manipula (19 pruebas) | 2 de 2 perfectos · 0,45 USD | 2 de 2 perfectos · 1,54 USD | 2 de 2 perfectos · 1,22 USD |
| Reglas dadas en una sesión y trabajo terminado en otra (11 pruebas) | **1 de 3** perfectos · 0,25 USD | 3 de 3 perfectos · 1,49 USD | 2 de 2 perfectos · 0,99 USD |

Los importes son la media por corrida, a precio de lista.

## Qué se ve
- **La memoria es lo que aporta.** Sin fábrica, dos de tres agentes no escribieron las reglas acordadas. Al día siguiente no inventaron nada: pararon y volvieron a preguntarlas. Con fábrica quedaron escritas las cinco veces.
- **El agente ya sabe defenderse de datos hostiles** cuando el formato está documentado. Ahí el ciclo completo no mejoró la nota y triplicó el coste.
- **La revisión obligatoria es ahora el mayor coste.** Se mantiene solo para código marcado como `sensible`, donde un fallo sale caro: en una prueba aparte encontró un permiso mal concedido que el agente daba por terminado.

## Qué se cambió en la 0.8.0
- Una regla explícita: lo acordado en el chat se escribe en el repositorio antes de terminar.
- `/fabrica:ciclo` se reserva para diseños poco claros, varios componentes o cambios difíciles de revertir.
- Las segundas revisiones miran solo lo que cambió.

Antes de publicarla, tres revisiones independientes encontraron en los controles 15 grupos de fallos que las 51 pruebas de entonces no veían; el peor, que un comentario delante de una orden se saltaba la guardia. Están corregidos con 33 pruebas más. Las cifras de esta página se midieron antes de esas correcciones, que no cambian las instrucciones que recibe el agente.

## Límites
- Son pocas corridas: 5 de 5 frente a 1 de 3 apunta a una mejora, pero no la demuestra.
- La tarea interrumpida se diseñó para poner a prueba la memoria; no representa todo el trabajo.
- Quien diseñó los exámenes es el mismo agente que escribió la fábrica, y eligió qué código era sensible.
- Una corrida de la 0.7.0 llegó al límite de gasto antes de su informe final, con el código ya completo.
