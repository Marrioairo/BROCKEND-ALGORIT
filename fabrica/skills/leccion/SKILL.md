---
name: leccion
description: Registra o poda lecciones duraderas del proyecto en .fabrica/lecciones.md, que se inyectan en cada sesión. Úsalo cuando el usuario corrija la forma de trabajar, cuando un error costoso pueda repetirse o cuando pida recordar algo para el futuro.
argument-hint: "[qué aprendimos]"
---

# Registrar una lección

Lección: $ARGUMENTS

1. **¿Merece existir?** Solo si se repetirá y no es evidente leyendo el código.
2. **¿Se puede automatizar?** Una prueba, una regla de lint o una verificación en `.fabrica/config.json` vale más que un texto. Si es posible, propónla en lugar de la lección.
3. **Escríbela** en `.fabrica/lecciones.md` como una línea: `- Cuando <situación>, <acción>, porque <causa>.` Sin secretos ni datos personales: el archivo se versiona.
4. **Poda.** Lee el archivo entero: fusiona duplicados y elimina lo obsoleto. Solo se inyectan los últimos 4000 caracteres.
5. Si vale para cualquier proyecto, díselo al usuario: es candidata a `protocolos/nucleo.md` de la fábrica.
