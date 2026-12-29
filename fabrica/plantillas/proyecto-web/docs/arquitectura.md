# Arquitectura

Modelo C4: de fuera hacia dentro. Actualízalo en el mismo cambio que altere lo que describe.

## 1. Contexto

```mermaid
flowchart LR
  visitante([Quien visita la web]) --> web[Proyecto web]
  web --> avisos[(Fuente de avisos, ajena)]
```

Si la fuente de avisos falla, la web sigue funcionando y muestra un texto de respaldo.

## 2. Contenedores

```mermaid
flowchart LR
  navegador([Navegador]) -->|archivos| estaticos[Páginas estáticas<br/>dist/]
  navegador -->|/api/*| funcion[Función en el borde<br/>src/]
  funcion -->|HTTPS, máx. 2 s| avisos[(Fuente de avisos)]
```

Los dos viven en un único Worker de Cloudflare: se despliegan y se deshacen juntos.

## 3. Componentes

```mermaid
flowchart LR
  entrada[index.js<br/>entrada HTTP] --> caso[aplicacion/obtener-aviso]
  caso --> dominio[dominio/aviso]
  caso --> puerto{{puertos/fuente-avisos}}
  http[adaptadores/fuente-http] -.implementa.-> puerto
  http --> resiliencia[adaptadores/resiliencia]
  entrada --> http
```

Arquitectura hexagonal: las flechas de dependencia van hacia el dominio. `herramientas/validar.js` lo comprueba.

| Patrón | Dónde | Comportamiento |
|---|---|---|
| Tiempo máximo | `resiliencia.js` | 2 s por intento |
| Reintento | `resiliencia.js` | 3 intentos con espera creciente; no repite un 4xx, salvo 429 |
| Cortacircuitos | `resiliencia.js` | Tras 5 fallos seguidos deja de insistir 30 s. Cada instancia lleva su cuenta |
| Degradación | `obtener-aviso.js` | Devuelve el respaldo con `degradado: true` |

## 4. Código

El código es la referencia. Lo que no se ve en él, y por qué es así, va aquí:

- Los textos están en `publico/textos.json`, fuera del HTML, para que corregir uno sea un cambio que se pueda comprobar solo.
