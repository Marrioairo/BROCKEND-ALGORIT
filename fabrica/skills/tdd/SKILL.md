---
name: tdd
description: Desarrollo guiado por pruebas (rojo, verde, refactor). Úsalo al implementar comportamiento nuevo o corregir un bug en código que se pueda probar automáticamente.
argument-hint: "[comportamiento a construir o bug]"
---

# TDD

Haz una lista de los comportamientos a probar, del más simple al más raro. Toma uno y recorre el ciclo; no escribas todas las pruebas de golpe, ni siquiera las de una misma rebanada.

1. **Rojo.** Escribe una prueba para un solo comportamiento y ejecútala. Debe fallar **por la razón esperada**: una aserción incumplida, no un error de importación o de sintaxis. Si el módulo o la función aún no existe, crea antes un esqueleto que devuelva un valor incorrecto y vuelve a ejecutar. Si pasa a la primera, el comportamiento ya existe o la prueba no comprueba nada; averigua cuál.
2. **Verde.** Escribe lo mínimo para que pase. Ejecuta también las pruebas cercanas.
3. **Refactor.** Con todo en verde, elimina duplicación y aclara nombres, en código y pruebas, sin cambiar comportamiento. Vuelve a ejecutar.

En un bug, la primera prueba lo reproduce: sin rojo previo no hay prueba de que lo arreglaste.

## Buenas pruebas
- Comprueban comportamiento observable a través de la interfaz pública, no detalles internos: un refactor no debería romperlas.
- El nombre dice la situación y el resultado esperado.
- Son deterministas: controla reloj, azar, red y orden.
- Simula solo lo externo (red, tiempo, servicios de terceros). Si simulas tu propia lógica, pruebas la simulación.
- Si el código interpreta lo que produce otro programa, los ejemplos salen de ese programa en ejecución, con las configuraciones que tendrá el cliente. Los inventados repiten tus propias suposiciones: un servidor SSH que solo admite claves, en su configuración normal, no registra los rechazos como «Failed».
- El valor esperado se escribe a mano o sale de los requisitos; no se copia de la salida del programa.

## Cuándo no
Configuración, prototipos desechables, estilos visuales o código heredado sin puntos de prueba. En el heredado, fija primero el comportamiento actual con una prueba de caracterización. Si te saltas TDD, dilo y explica cómo verificaste.
