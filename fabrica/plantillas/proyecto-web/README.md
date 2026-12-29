# Proyecto web

Web estática con una función en el borde, para Cloudflare. Necesita Node 22 o posterior.

```
npm ci
npm run local   # la web en http://localhost:8787
npm run todo    # reglas, lint, pruebas y escenarios
```

- [Arquitectura](docs/arquitectura.md)
- `features/`: qué tiene que cumplir la web. Es la especificación, y manda sobre el código.

## Cómo se cambia algo

1. **Qué debe hacer.** Escribe el escenario en `features/`. Si cambia uno que ya existe, va solo, en su propio pull request, y lo aprueba una persona.
2. **Hacerlo.** La auditoría usa los escenarios, reglas y herramientas de la rama principal: tocarlos junto con el código la hace fallar.
3. **Fusionar.** Lo hace una persona. Las erratas de `publico/textos.json` se etiquetan `bajo-riesgo`: pocas letras, sin tocar cifras, enlaces ni palabras que cambien lo que se promete.

Cuando se aprueba un escenario cambiado, la auditoría de los demás cambios falla hasta que llegue el código que lo cumple. Fusiona las dos partes seguidas.

Un fallo del agente que se repite se convierte en una regla de `.fabrica/reglas.json`.

## Activar la vista previa

Hace falta una cuenta de Cloudflare. `wrangler preview` está en beta abierta.

1. En Cloudflare, crea un token que solo pueda editar Workers Scripts, mejor en una cuenta sin nada de producción.
2. En GitHub, crea el entorno `vista-previa` y limítalo a la rama `main` (*Deployment branches*). Es lo que impide que una rama lea los secretos: si tu plan no lo permite en repositorios privados, no sigas.
3. Guarda en ese entorno los secretos `CLOUDFLARE_API_TOKEN` y `CLOUDFLARE_ACCOUNT_ID`.
4. Crea la variable del repositorio `VISTA_PREVIA` con el valor `si`.

Se publica cuando la auditoría de un cambio termina en verde. Las vistas previas son públicas para quien tenga el enlace; para cerrarlas, usa Cloudflare Access.

En `wrangler.json`, `vars` es producción y `previews.vars`, las vistas previas: nunca pongas ahí datos reales. `FUENTE_AVISOS` es la dirección que devuelve `{"texto": "...", "nivel": "info|alerta"}`; vacía, se muestra el aviso de respaldo.

## Medir

```
GITHUB_TOKEN=… node herramientas/metricas.js --repo dueño/nombre --dias 30
```

Cuando un fallo llegue a producción, abre una incidencia con la etiqueta `escape` que cite el cambio culpable (`#12`) y añade el escenario que lo habría visto.
La fusión automática no está activa. Actívala solo cuando haya al menos 20 cambios `bajo-riesgo` fusionados y ninguno escapado.
