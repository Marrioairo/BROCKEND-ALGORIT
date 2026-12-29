---
name: iniciar
description: Exporta la fábrica a un proyecto, el actual o el de otra carpeta, detectando su tecnología (Rust, Go, COBOL, Node, Python) y dejando activas sus verificaciones. Úsalo cuando el usuario quiera activar, instalar, exportar o configurar la fábrica en un repositorio.
argument-hint: "[ruta del proyecto]"
---

# Llevar la fábrica a un proyecto

Destino: $ARGUMENTS (si está vacío, el proyecto actual).

1. Ejecuta el preparador. No sobrescribe configuración existente:

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/herramientas/preparar.py" <ruta>
   ```

   Usa `--perfil <nombre>` (repetible) si no detecta bien la tecnología. Añade `--autonomo` solo si el usuario quiere trabajar sin interrupciones: acepta ediciones de archivos sin preguntar. Añade `--publico` si el repositorio es público. Si el proyecto lo programa otro equipo, usa `--revision`: solo se lee y se informa; salta los pasos 2 a 4 y no subas estos archivos al repositorio del equipo sin su acuerdo.

   Si ese equipo programa con otro agente, como Antigravity, ofrece `${CLAUDE_PLUGIN_ROOT}/plantillas/AGENTS.md`: las mismas reglas para quien programa. Se copia a la raíz del repositorio solo con el acuerdo del equipo, y si ya hay un `AGENTS.md` se propone qué añadir, sin sobrescribirlo. Son instrucciones, no controles: nada obliga al otro agente a cumplirlas.
2. **Contrasta lo generado con el proyecto real.** Es un punto de partida: mira CI, `Makefile` y la documentación. Ajusta comandos, carpetas de `tdd`, qué código es `sensible` (busca lo que decide permisos, dinero, secretos o lee datos que escribe un atacante; el preparador solo adivina por nombres) y, en COBOL, el dialecto (`-std=`) y el formato (`-free`). En monorepos los manifiestos pueden estar en subcarpetas.
3. **Ejecuta cada verificación.** Deja solo las que terminan solas, no modifican archivos, no tocan servicios externos y pasan hoy. Si una falla, muéstralo y pregunta qué hacer: una puerta que nace en rojo se acaba ignorando.
4. Si no hay pruebas, dilo y propón la primera, sobre el comportamiento más crítico. No la crees sin acuerdo. En COBOL, compilar no prueba nada del negocio: propón pruebas de caracterización con `fabrica:finanzas-cobol-rust`.
5. Resume qué quedó protegido y qué no. Recomienda versionar `.fabrica/` y `.claude/settings.json`. Avisa de que los permisos y el plugin se activan al abrir Claude Code en esa carpeta y aceptar que es de confianza.

## Campos de `.fabrica/config.json`
- `verificar`: nombre → comando. Corren cada vez que el agente termina con cambios; deja lo lento para CI.
- `tdd` (opcional): si cambia `codigo` y ninguna de `pruebas`, avisa una vez por sesión. Los patrones se comparan con la ruta desde la raíz y `*` incluye subcarpetas. `marcas` son textos que, si aparecen en líneas nuevas, cuentan como prueba; sirve para pruebas dentro del propio archivo, como `#[test]` en Rust.
- `sensible`: patrones del código que exige revisión independiente. Se parte del commit con que empezó la sesión y de lo que ya está en la rama principal remota. Si cambia, el agente no termina sin lanzar `fabrica:revisor` sobre esa versión o avisar de que falta, y `git push` pide confirmación. No cuentan los archivos de `tdd.pruebas`. Vacío lo desactiva.
- `protegido`: patrones de archivos que el agente no cambia sin permiso, como los escenarios de aceptación. Crear uno nuevo no pregunta. Desde la terminal no se detecta: lo que obliga es una auditoría que use los de la rama principal, como la de `fabrica:proyecto-web`.
- `modo`: `"revision"` bloquea editar, compilar y ejecutar pruebas, y apaga la puerta de calidad. Para proyectos que programa otro equipo.
- `publico`: `true` pide confirmación antes de cada `git push`.
- `tiempo_max`: segundos en total para todas las verificaciones (300 por defecto, tope 840).
- `max_intentos`: rechazos seguidos antes de dejar terminar en rojo (3 por defecto).
