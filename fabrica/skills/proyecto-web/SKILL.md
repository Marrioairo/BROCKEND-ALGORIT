---
name: proyecto-web
description: Crea un proyecto web para Cloudflare con arquitectura hexagonal, documentos C4 y escenarios Gherkin protegidos, y explica cómo trabajar en él. Úsalo cuando el usuario quiera empezar una web o una función en el borde, o cuando la auditoría de uno de estos proyectos falle.
argument-hint: "[nombre] [carpeta]"
---

# Proyecto web

```
python3 "${CLAUDE_PLUGIN_ROOT}/herramientas/nuevo.py" <nombre> <carpeta>
cd <carpeta> && npm ci && npm run todo
```

Sirve para webs estáticas con funciones pequeñas en Cloudflare. Para un sistema con base de datos propia o lógica pesada, usa otro diseño: `fabrica:ciclo`.

Después de crearlo:
1. Escribe con el usuario los escenarios de lo que la web tiene que hacer. Los de avisos son el ejemplo: consérvalos solo si la web tiene avisos.
2. Cuando los apruebe, constrúyelo por capas: dominio, caso de uso, puerto y adaptador. Toda llamada a la red va en un adaptador y dentro de `resistente`.
3. Actualiza `docs/arquitectura.md` en el mismo cambio que altere lo que describe.
4. Subirlo, crear su repositorio y conectar Cloudflare lo decide el usuario. Los pasos están en el `README.md` del proyecto.

## Cuando la auditoría falla
- **«Sepáralos».** El cambio toca código y algo protegido. Haz primero la propuesta con el escenario, la regla o la herramienta; la fusiona una persona. Nunca ajustes un escenario para que pase el código.
- **Fallan escenarios que no tocaste.** Lo roto es el código, salvo que se acabe de aprobar un escenario cambiado y falte su parte.
- **Un fallo que ya pasó antes** se añade a `.fabrica/reglas.json` con su motivo, en su propio cambio.
