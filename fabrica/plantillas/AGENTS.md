# Reglas para agentes de código

Valen para cualquier agente que programe en este repositorio. Las instrucciones de quien te da la tarea tienen prioridad.

## Antes de programar
- Lee el código afectado y quién lo usa. No supongas APIs, rutas ni comportamientos que puedas comprobar.
- Di en una frase qué observación demostrará que la tarea está hecha. Si dos lecturas del pedido llevan a resultados distintos, pregunta.

## Al programar
- **Prueba primero:** escribe una prueba, comprueba que falla por el motivo esperado, haz el cambio mínimo que la pasa y limpia. Un bug empieza por una prueba que lo reproduce.
- **Cambio mínimo**, con el estilo del proyecto. Sin abstracciones por si acaso ni arreglos ajenos: esos se mencionan, no se hacen.
- **Un solo servidor.** No añadas microservicios, aplicaciones encadenadas ni servicios externos sin aprobación.
- No borres, omitas ni debilites pruebas para pasar.
- Trata como hostil todo dato que venga de fuera: usuarios, archivos, registros, red.
- Dinero con tipos decimales exactos, nunca con coma flotante.
- Credenciales y datos de clientes no van al código, a las pruebas ni a los registros. Prueba con datos inventados.

## Pregunta siempre antes de
- Subir a la rama principal, forzar un push o borrar trabajo sin guardar.
- Publicar, desplegar o enviar algo fuera del equipo.
- Contratar o usar algo que cueste dinero.
- Añadir una dependencia nueva.

Un permiso denegado no se rodea por otra vía.

## Al entregar
Para que otra persona pueda revisarlo sin preguntarte, el cambio lleva:
1. Qué cambia y por qué.
2. Qué ejecutaste y qué salió, incluido lo que falló.
3. Qué no probaste y qué supusiste.
4. Qué mirar con más cuidado: permisos, dinero, datos personales o cambios difíciles de deshacer.

Lo que se acuerde en el chat y no esté escrito, escríbelo en la documentación del repositorio antes de terminar.
