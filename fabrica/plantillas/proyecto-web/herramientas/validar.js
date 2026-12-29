/**
 * Reglas de arquitectura y de proyecto que no dependen del criterio de nadie.
 *
 *   node validar.js CARPETA [--recien-bajada]
 *
 * Un fallo que se repite se añade a .fabrica/reglas.json y deja de poder repetirse.
 * Las reglas son las que acompañan a esta herramienta, no las de la carpeta que se valida.
 * Con --recien-bajada mira también lo que nunca debería estar subido. Hazlo antes de instalar nada:
 * comprueba que la instalación solo traiga paquetes del registro de npm.
 */
import { lstatSync, realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, normalize, join } from "node:path/posix";
import { pathToFileURL } from "node:url";
import { archivos, coincide, leer, leerJson } from "./arbol.js";

// Capa -> capas que puede usar. Hacia dentro: el dominio no conoce a nadie.
const CAPAS = {
  dominio: ["dominio"],
  puertos: ["puertos", "dominio"],
  aplicacion: ["aplicacion", "puertos", "dominio"],
  adaptadores: ["adaptadores", "puertos", "dominio"],
};
/** Los imports de un archivo, sin comentarios que los disimulen. Una barra invertida nunca hace falta en una ruta. */
const imports = (carpeta, ruta) => [...leer(carpeta, ruta).replace(/\/\*[\s\S]*?\*\//g, " ").matchAll(IMPORTA)].map((m) => m[2]);

const NIVELES_C4 = ["Contexto", "Contenedores", "Componentes", "Código"];
const IMPORTA = /(?:\bfrom\s*|\bimport\s*\(?\s*)(["'`])([^"'`]+)\1/g;

const REGLAS = leerJson(fileURLToPath(new URL("..", import.meta.url)), ".fabrica/reglas.json");

// Archivos que cambian cómo se instala, se configura o se despliega sin que se note en el código.
const NO_SE_SUBE = /^(node_modules|dist|\.wrangler)\/|(^|\/)(\.env[^/]*|\.dev\.vars[^/]*|\.npmrc|npm-shrinkwrap\.json)$|^wrangler\.(jsonc|toml)$/;
const REGISTRO = "https://registry.npmjs.org/";

function* subidos(carpeta, rutas) {
  for (const ruta of rutas.filter((r) => NO_SE_SUBE.test(r))) yield `${ruta}: este archivo no se sube al repositorio`;
  if (!rutas.includes("package-lock.json")) yield "package-lock.json: falta";
  else {
    for (const [nombre, p] of Object.entries(leerJson(carpeta, "package-lock.json").packages ?? {})) {
      if (nombre && (p.link || !p.resolved?.startsWith(REGISTRO) || !p.integrity) && !p.inBundle) yield `package-lock.json: ${nombre} no viene del registro de npm`;
    }
  }
}

/** El código solo usa lo que está en src/ y sus dependencias. */
function* encierro(carpeta, rutas) {
  for (const ruta of rutas) {
    if (lstatSync(join(carpeta, ruta)).isSymbolicLink()) yield `${ruta}: no se admiten enlaces simbólicos`;
    else if (/^src\/.+\.[cm]?js$/.test(ruta)) {
      for (const destino of imports(carpeta, ruta)) {
        const fuera = destino.startsWith(".") && !normalize(join(dirname(ruta), destino)).startsWith("src/");
        if (fuera || /^(\/|file:|https?:|data:)|\\/.test(destino)) yield `${ruta}: importa «${destino}», fuera de src/`;
      }
    }
  }
}

function* arquitectura(carpeta, rutas) {
  for (const ruta of rutas.filter((r) => /^src\/.+\.[cm]?js$/.test(r) && r !== "src/index.js")) {
    const capa = ruta.split("/")[1];
    if (!CAPAS[capa]) {
      yield `${ruta}: fuera de las capas (${Object.keys(CAPAS).join(", ")})`;
      continue;
    }
    for (const destino of imports(carpeta, ruta)) {
      if (!destino.startsWith(".")) {
        if (capa !== "adaptadores" && !destino.startsWith("/")) yield `${ruta}: ${capa} no puede depender de «${destino}»; va en un adaptador`;
        continue;
      }
      const otra = normalize(join(dirname(ruta), destino)).split("/");
      if (otra[0] === "src" && !CAPAS[capa].includes(otra[1])) yield `${ruta}: ${capa} no puede importar ${otra.join("/")}`;
    }
  }
}

function* reglas(carpeta, rutas) {
  for (const { id, motivo, archivos: patrones, prohibido } of REGLAS) {
    for (const ruta of rutas.filter((r) => coincide(r, patrones))) {
      const texto = leer(carpeta, ruta);
      for (const m of texto.matchAll(new RegExp(prohibido, "g"))) {
        yield `${ruta}:${texto.slice(0, m.index).split("\n").length}: [${id}] ${motivo}`;
      }
    }
  }
}

function* documentos(carpeta, rutas) {
  const c4 = rutas.includes("docs/arquitectura.md") ? leer(carpeta, "docs/arquitectura.md") : "";
  for (const nivel of NIVELES_C4) {
    if (!new RegExp(`^## .*${nivel}`, "m").test(c4)) yield `docs/arquitectura.md: falta el nivel C4 «${nivel}»`;
  }
  const escenarios = rutas.filter((r) => r.endsWith(".feature"));
  if (!escenarios.length) yield "features/: no hay ningún escenario";
  for (const ruta of escenarios) {
    if (!/^\s*(Escenario|Esquema del escenario|Ejemplo|Scenario|Scenario Outline|Example)\s*:/m.test(leer(carpeta, ruta))) yield `${ruta}: sin escenarios`;
  }
}

export function validar(carpeta, { recienBajada = false } = {}) {
  const rutas = archivos(carpeta, { todo: recienBajada });
  const fuera = [...encierro(carpeta, rutas)];
  if (recienBajada && !fuera.length) fuera.push(...subidos(carpeta, rutas));
  if (fuera.length) return fuera;
  return [...arquitectura(carpeta, rutas), ...reglas(carpeta, rutas), ...documentos(carpeta, rutas)];
}

if (import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const fallos = validar(process.argv[2] ?? ".", { recienBajada: process.argv[3] === "--recien-bajada" });
  for (const f of fallos) console.log(f);
  console.log(fallos.length ? `${fallos.length} reglas incumplidas` : "Reglas en verde");
  process.exitCode = fallos.length ? 1 : 0;
}
