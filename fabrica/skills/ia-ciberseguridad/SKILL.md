---
name: ia-ciberseguridad
description: Guía para evaluar o mejorar modelos y herramientas de IA para ciberseguridad, y para dejar un agente trabajando en consola sin interrupciones de forma segura. Úsala antes de empezar ese trabajo.
---

# IA para ciberseguridad

Trabajo defensivo o con autorización: antes de actuar sobre un sistema, ten por escrito alcance, fechas y qué está excluido. Sin eso, solo laboratorio propio. Un hallazgo se demuestra con el mínimo impacto.

## Mejorar un modelo
Sin medición no hay mejora. En este orden, y pasa al siguiente solo si el anterior no alcanza:

1. **Evaluación:** 30 a 100 casos reales anonimizados o sintéticos, con respuesta verificable por código cuando se pueda. Incluye casos limpios: en seguridad, las falsas alarmas cuestan tanto como los fallos. Reserva una parte que no se mira al ajustar.
2. **Punto de partida:** mide el modelo sin cambios, varias veces por caso, porque varía.
3. **Contexto y herramientas:** instrucciones, ejemplos, escáneres y analizadores reales, salida estructurada, y un verificador que intente refutar cada hallazgo. Suele dar la mayor ganancia por su costo.
4. **Recuperación** de documentación, avisos y políticas, si falla por falta de conocimiento.
5. **Ajuste fino** de un modelo abierto, si hay datos propios suficientes con licencia y permiso. Consulta la documentación actual del modelo y de la herramienta de entrenamiento. Comprueba duplicados entre entrenamiento y evaluación, y que no empeore lo que ya hacía bien.

Informa precisión, cobertura, costo y latencia frente al punto de partida, con el número de casos. Con pocos casos, una diferencia pequeña es ruido.

## Trabajo autónomo en consola
Quitar interrupciones se logra acotando el daño posible, no quitando controles:

- Entorno desechable (contenedor, máquina virtual o sesión en la nube) con solo el repositorio de la tarea, sin credenciales de producción ni de otros clientes.
- Red con lista permitida. Imprescindible si analiza muestras o contenido hostil, que puede intentar dar órdenes al agente.
- Permisos concretos para lo rutinario (compilar, probar); lo irreversible sigue preguntando.
- Límites de tiempo y costo, registro de lo ejecutado, y resultado en una rama que una persona revisa.

## Hallazgos
Cada uno con ubicación, condición de explotación, impacto, evidencia reproducible y corrección. Separa confirmado de sospecha. La prueba de regresión falla antes del arreglo y pasa después. Los secretos encontrados se informan recortados y se rotan; borrarlos del código no basta.
