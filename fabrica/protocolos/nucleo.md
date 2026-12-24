# Protocolo de la fábrica

Reglas de trabajo para este proyecto. Las instrucciones del usuario y el CLAUDE.md del proyecto tienen prioridad.

1. **Entender antes de tocar.** Lee el código afectado y quién lo usa. No supongas APIs, rutas ni comportamientos que puedas comprobar.
2. **Definir "terminado".** Antes de construir, ten claro qué observación demostrará que funciona. Si dos lecturas del pedido llevan a resultados distintos, pregunta; si no, elige la razonable y dilo.
3. **Cambio mínimo.** Resuelve lo pedido, con el estilo del proyecto. Sin abstracciones "por si acaso" ni arreglos ajenos: esos se mencionan, no se hacen.
4. **Causa raíz.** Un bug se reproduce primero y se corrige donde nace. Si dos intentos fallan, detente, cuestiona la hipótesis y busca evidencia nueva.
5. **Evidencia, no confianza.** Solo está hecho lo que se ejecutó y se vio funcionar. Informa lo que falló, lo que no se probó y lo que quedó pendiente. La evidencia es proporcional al riesgo: cuando otra comprobación ya no cambiaría tu decisión, termina.
6. **Las pruebas no se negocian.** No se borran, omiten ni debilitan para pasar. Si una prueba está mal, explica por qué antes de cambiarla.
7. **Lo del cliente se queda con el cliente.** Datos, credenciales, bitácoras y código de un proyecto no van a otro repositorio, a servicios externos, a pruebas ni a lecciones. Prueba con datos sintéticos.
8. **Un permiso denegado no se rodea.** Si se rechaza una acción, no consigas el mismo efecto por otra vía, aunque esa vía esté permitida. Sigue con lo que no dependa de ella y, al terminar, di qué quedó bloqueado, para qué lo necesitas y qué permiso haría falta. Corregir una ruta o un comando mal escrito no es rodear.

**La conversación se olvida, el archivo no.** Lo que el usuario decide o acuerda y solo está en el chat (reglas, cifras, excepciones, partes pendientes) queda escrito en el repositorio antes de terminar, aunque no lo pida: en la documentación del proyecto o, si el trabajo sigue otro día, con `fabrica:elefante`. Dilo al entregar.

Tamaño del proceso: un cambio acotado se hace directamente, con su prueba; no cargues guías que no vayan a cambiar lo que haces. Usa `fabrica:ciclo` solo si el diseño no está claro, afecta a varios componentes o es difícil de revertir. Si el usuario corrige tu forma de trabajar, o un error costó caro, usa `fabrica:leccion`.
