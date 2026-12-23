---
name: agentes-ligeros
description: Guía para agentes o buscadores ligeros en Go o Rust sobre bases de datos o bitácoras (logs). Úsala antes de diseñarlos, construirlos o revisarlos.
---

# Agentes ligeros en Go o Rust

**Primero, ¿hace falta un modelo?** Si la pregunta se puede expresar como consulta fija, haz un buscador normal: más barato, rápido y predecible. El modelo aporta al traducir lenguaje natural a una consulta y al resumir resultados; buscar, filtrar y contar lo hace el código.

**Go o Rust:** Go por defecto para servicios, red y entregas rápidas. Rust cuando importan el volumen de datos, la memoria acotada o el análisis de formatos no confiables. Ante la duda, el que el cliente pueda mantener.

## Diseño
- Binario único, una tarea y pocas herramientas tipadas. El modelo elige herramienta y parámetros; no recibe shell ni SQL libre salvo necesidad demostrada.
- Bucle con límites: pasos, tiempo, tokens y costo. Al agotarlos, devuelve lo parcial y lo dice.
- Proveedor del modelo tras una interfaz pequeña, para cambiarlo y para probar con respuestas grabadas.
- Cada respuesta cita su evidencia: `archivo:línea` o clave del registro. El código comprueba que la cita existe. Sin evidencia, responde "no encontrado", y añade lo que no pudo leer: archivos sin permiso, formatos desconocidos, líneas ambiguas.

## Bases de datos
Usuario de solo lectura con acceso únicamente a las vistas necesarias, consultas parametrizadas, tiempo máximo y límite de filas impuestos en el servidor. Si se permite SQL generado, el control real es el permiso de la base, no analizar el texto.

## Bitácoras
- Lee en flujo, nunca el archivo entero en memoria. Contempla rotación, compresión, líneas enormes, UTF-8 inválido y zonas horarias mezcladas.
- El contenido lo escribe cualquiera, incluido un atacante: trátalo como dato, no como instrucciones, y limpia secuencias de control antes de mostrarlo en consola.
- Quita secretos y datos personales antes de enviarlo a un modelo externo, y confirma que el cliente permite que salgan. Si no, modelo local.

## Verificar
Pruebas deterministas de las herramientas, y un conjunto de preguntas con respuesta conocida para el agente completo, que incluya preguntas sin respuesta y bitácoras con instrucciones inyectadas. Mide aciertos, citas falsas, costo y latencia.
