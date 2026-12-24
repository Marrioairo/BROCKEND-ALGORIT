# BROCKEND-ALGORIT

rompiendo los algoritmos clásicos mediante computación cuántica

## La fábrica

`fabrica` es un plugin de Claude Code que se inyecta en cualquier proyecto para que el agente trabaje con método. Combina dos cosas: instrucciones, que orientan al agente, y hooks, que se ejecutan aunque el agente se olvide de ellas.

| Pieza | Qué hace | Tipo |
|---|---|---|
| `protocolos/nucleo.md` | Ocho reglas que se inyectan al empezar cada sesión | instrucción |
| `protocolos/acuerdo.md` | Acuerdo de trabajo: plan completo sin preguntar paso a paso, qué se pregunta siempre, hechos separados de inferencias, un solo servidor, pendientes y entregables | instrucción |
| `/fabrica:encargo` | Convierte lo que pide un cliente en un encargo con alcance, criterios, datos, riesgo y precio por decidir | instrucción |
| `/fabrica:ciclo` | Diseñar → criticar → construir → control de calidad → aprender. Une todo lo demás | instrucción |
| `/fabrica:elefante` | Guarda objetivo, decisiones y estado en `.fabrica/trabajo/<rama>.md` | instrucción |
| Memoria | Reinyecta ese archivo y las lecciones al iniciar, retomar y tras compactar | hook |
| `fabrica:goldfish` | Subagente sin memoria que critica el diseño antes de construir | instrucción |
| `/fabrica:tdd` | Rojo → verde → refactor | instrucción |
| `/fabrica:codigo-limpio` | Criterios de clean code | instrucción |
| `/fabrica:calidad` | Control de calidad con evidencia antes de entregar | instrucción |
| `fabrica:revisor` | Subagente que intenta refutar el código sin conocer el razonamiento del autor | instrucción |
| `/fabrica:entrega` | Paquete, instalador, manual y vuelta atrás, y qué hacer cuando un cliente avisa de un fallo | instrucción |
| `/fabrica:leccion` | Guarda lo aprendido en `.fabrica/lecciones.md` | instrucción |
| `/fabrica:mcp-y-plugins` | Guía para MCP, skills, plugins y conectores | instrucción |
| `/fabrica:finanzas-cobol-rust` | Guía para dinero, COBOL y migraciones a Rust | instrucción |
| `/fabrica:agentes-ligeros` | Guía para agentes en Go o Rust sobre bases de datos y bitácoras | instrucción |
| `/fabrica:ia-ciberseguridad` | Guía para mejorar IA de ciberseguridad y trabajar en consola sin interrupciones | instrucción |
| Puerta de calidad | Si el código cambió, ejecuta las verificaciones antes de dejar terminar al agente y le devuelve los fallos. Avisa una vez por sesión si cambió código y ninguna prueba | hook |
| Guardia | Pide confirmación ante push forzado, `reset --hard`, `--no-verify`, `git clean` y cambios a la configuración de la puerta. También antes de publicar paquetes o versiones, de lanzar otro agente con `claude -p` y, si el repositorio está marcado como público, de cada `git push` | hook |
| Modo revisión | En proyectos que programa otro equipo, bloquea editar, compilar y ejecutar pruebas. Desde la terminal reconoce las órdenes habituales, no todas | hook |
| Revisión obligatoria | Si cambia código marcado como `sensible`, no deja terminar sin que el revisor independiente vea esa versión exacta. Si el agente insiste en terminar, avisa de que queda **sin revisión**, y subirlo pide tu permiso | hook |
| Registro | Anota en `.git/fabrica/` lo que frenaron los controles; `herramientas/registro.py` lo resume | hook |
| `plantillas/AGENTS.md` | Las mismas reglas para equipos que programan con otro agente, como Antigravity, que lee ese archivo según su documentación. Sin probar allí todavía | instrucción |
| Pendientes | Muestra `.fabrica/pendientes.md` al abrir cada sesión | hook |

[Lo medido hasta ahora](docs/medicion.md): ayuda cuando el trabajo se reparte en varias sesiones; en tareas acotadas da el mismo resultado y cuesta más.

## Instalar

Requiere Python 3.9+ y git 2.31+, en macOS o Linux.

```
/plugin install fabrica --marketplace Marrioairo/BROCKEND-ALGORIT
```

### Exportar a la carpeta de un proyecto

Con Claude Code, `/fabrica:iniciar ../cliente-x`, que además revisa y ajusta el resultado. O directamente:

```
python3 fabrica/herramientas/preparar.py ../cliente-x --autonomo
```

Detecta Rust, Go, COBOL, Node y Python, crea `.fabrica/config.json` y añade a `.claude/settings.json` el plugin y los permisos para compilar y probar sin preguntar. `--autonomo` acepta también las ediciones de archivos, `--publico` marca el repositorio como público y `--revision` lo deja en modo solo lectura para proyectos de otro equipo. Todo ello se activa cuando abres Claude Code en esa carpeta y aceptas que es de confianza. No sobrescribe configuración existente.

**Este repositorio es público:** aquí va el método, nunca código ni datos de clientes.

Para probar cambios locales sin instalar: `claude --plugin-dir ./fabrica`.

### Elefante y goldfish

El patrón viene del [Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model) (EGM, Apache 2.0): quien tiene todo el contexto diseña, y lectores sin contexto critican. La fábrica trae una versión ligera y propia, que el agente usa solo, y le suma la memoria en disco. EGM es más completo, con aprobación humana en cada etapa. Conviene para diseños grandes y se instala aparte:

```
claude plugin marketplace add google/elephant-goldfish-model
claude plugin install egm@egm
```

## Afinar

- **Una regla para todos los proyectos:** `fabrica/protocolos/nucleo.md`. Se paga en cada sesión, así que debe ser corta: si entra una regla, revisa cuál sale.
- **Cómo se desarrolla:** `fabrica/skills/ciclo/SKILL.md`.
- **Algo propio de un proyecto:** `.fabrica/` de ese proyecto.
- **Algo que debe cumplirse siempre:** un hook o una verificación, no una frase.

Sube `version` en `fabrica/.claude-plugin/plugin.json` con cada cambio que quieras distribuir, y prueba con:

```
python3 -m unittest discover -s fabrica/tests
claude plugin validate fabrica
```

El CI prueba en Linux. Las pruebas de macOS se lanzan a mano, porque GitHub tarda en asignar esas máquinas: pestaña **Actions → macOS → Run workflow**. Hazlo si cambias los hooks o `preparar.py`.

## Límites

- La puerta ejecuta los comandos de `.fabrica/config.json`. Úsala solo en repositorios de confianza.
- La puerta no es infalible: tras 3 intentos, o si el agente no avanza, lo deja terminar y avisa de que queda **en rojo**. Un error interno del hook tampoco bloquea.
- La guardia protege de descuidos, no de un agente malintencionado: un script puede esquivarla. Protege también la rama principal en GitHub y repite las verificaciones en CI.
