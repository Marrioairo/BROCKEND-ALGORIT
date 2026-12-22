---
name: iniciar
description: Prepara un proyecto para la fábrica creando .fabrica/config.json con sus verificaciones reales. Úsalo cuando el usuario quiera activar, instalar o configurar la fábrica o su puerta de calidad en un repositorio.
---

# Iniciar la fábrica en un proyecto

1. Descubre los comandos que el proyecto ya usa (CI, `package.json`, `Makefile`, `pyproject.toml`, etc.): pruebas, tipos, lint, compilación. No inventes herramientas que no tiene.
2. Ejecuta cada comando. Incluye solo los que terminan solos, no modifican archivos, no tocan servicios externos y pasan hoy. Si uno falla, muéstralo y pregunta qué hacer: una puerta que nace en rojo se acaba ignorando.
3. Escribe `.fabrica/config.json`:

```json
{
  "verificar": {
    "lint": "npm run lint",
    "pruebas": "npm test"
  },
  "tdd": {
    "codigo": ["src/*"],
    "pruebas": ["tests/*", "*.test.*"]
  },
  "tiempo_max": 300,
  "max_intentos": 3
}
```

   `tiempo_max` son segundos en total (tope 840), repartidos por igual entre las verificaciones. La puerta corre cada vez que el agente termina con cambios, así que elige una selección rápida y deja lo lento para CI.
   `tdd` es opcional: si cambia código y ninguna prueba, la puerta se lo recuerda al agente una vez por sesión. Los patrones se comparan con la ruta desde la raíz y `*` incluye subcarpetas. Ajústalos a la estructura real, o quítalo si el proyecto no tiene pruebas.
4. Si no hay ninguna prueba, dilo y propón la primera, sobre el comportamiento más crítico. No la crees sin acuerdo.
5. Resume qué quedó protegido y qué no. Recomienda versionar `.fabrica/`.
