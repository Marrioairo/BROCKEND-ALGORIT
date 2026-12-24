---
name: entrega
description: Prepara lo que recibe el cliente (paquete, instalador, manual, vuelta atrás) y atiende sus avisos de fallo después. Úsalo al publicar una versión, escribir un instalador o un manual, o cuando un cliente informe de un problema.
argument-hint: "[qué se entrega o qué aviso llegó]"
---

# Entrega y soporte

Asunto: $ARGUMENTS

## Entregar
Aplica antes `fabrica:calidad` al código. Después:

1. **Paquete.** Un solo comando lo genera desde un commit limpio y sale igual si se repite. Lleva la versión dentro (`-version` la muestra), el manual, las licencias de las dependencias y las sumas de verificación.
2. **Instalador.** Suele correr como administrador en una máquina ajena: es código sensible siempre, aunque sean veinte líneas. Que cumpla:
   - Comprueba antes de cambiar nada, y al final ejecuta el programa instalado antes de decir que está instalado.
   - Solo toca lo que puede reconocer como suyo. Nunca borra de forma recursiva ni sigue enlaces que no creó.
   - Como administrador, se niega a trabajar en carpetas donde otro usuario pueda escribir.
   - Si se corta o falla a mitad, sigue funcionando la versión anterior.
3. **Vuelta atrás y desinstalación.** Un comando cada una, probadas. Desinstalar no toca los datos del cliente.
4. **Manual de una página:** qué hace y qué no, instalar, usar, volver atrás, avisar de un problema y qué datos salen de la máquina. Una prueba ejecuta sus comandos **tal como están escritos**.
5. **Sistema limpio.** Prueba el recorrido entero (instalar, actualizar, volver, desinstalar) en CI, en cada sistema que prometes y sin red. Piensa en el equipo del cliente: idioma del sistema, otra arquitectura, disco lleno, versión anterior presente.
6. **Revisión independiente** con `fabrica:revisor` del instalador y el manual, repetida hasta que la versión exacta que se entrega no tenga nada que lo impida.

**Salida:** CI en verde en sistemas limpios, revisión sin bloqueantes, y escrito qué no se probó. Publicar o enviar el paquete lo decide el usuario.

## Atender un aviso
1. Pide versión, comando exacto, qué esperaba y qué salió. Sin datos reales: la línea que falla, con valores inventados del mismo tipo.
2. Si el cliente está parado, propón volver a la versión anterior antes de investigar.
3. Reprodúcelo con datos sintéticos y conviértelo en una prueba que falle (`fabrica:tdd`). Si no puedes reproducirlo, dilo; no entregues un arreglo a ciegas.
4. Corrige la causa, busca el mismo fallo en sitios parecidos y entrega una versión nueva por el camino de arriba.
5. Anota en `docs/registro.md` qué falló y qué control debió verlo. Si puede repetirse en otros proyectos, `fabrica:leccion`, sin datos del cliente.

## Registro del encargo
Al entregar y tras cada aviso, actualiza `docs/registro.md` en el repositorio privado del cliente. Es lo que dice si trabajamos mejor, así que solo lleva cifras medidas; lo que no se midió se deja como «no medido».

| Versión | Fecha | Tiempo | Coste | Fallos vistos antes de entregar | Fallos que vio el cliente |
|---|---|---|---|---|---|

`python3 "${CLAUDE_PLUGIN_ROOT}/herramientas/registro.py" <ruta>` resume lo que frenaron los controles automáticos en esa copia. El coste lo muestra `/cost`; con un plan de suscripción es una estimación, no la factura.
