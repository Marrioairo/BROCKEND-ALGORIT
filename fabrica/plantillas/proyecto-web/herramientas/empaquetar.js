/**
 * Convierte un cambio en un paquete inerte, listo para desplegar.
 *
 *   node empaquetar.js --base CARPETA --candidato CARPETA --salida CARPETA_NUEVA
 *
 * Se hace SIN credenciales. Del cambio solo entran src/, publico/ y sus dependencias; la configuración y
 * wrangler son los de `base`. Quien tiene el token despliega después la salida: un único archivo ya
 * unido, archivos estáticos y la configuración de `base`. Así, nada del cambio decide qué se lee ni qué
 * se ejecuta cuando el token está presente.
 */
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, lstatSync, mkdirSync, mkdtempSync, readdirSync, realpathSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { archivos, leerJson, opciones } from "./arbol.js";

const { base, candidato, salida } = opciones(process.argv.slice(2), "base", "candidato", "salida");
const carpeta = realpathSync(mkdtempSync(join(tmpdir(), "paquete-")));
const wrangler = resolve(base, "node_modules/wrangler/bin/wrangler.js");

function correr(que, ...orden) {
  const r = spawnSync(process.execPath, orden, { cwd: carpeta, encoding: "utf8", timeout: 120_000 });
  if (r.status !== 0) throw new Error(`${que}: ${(r.stderr + r.stdout).slice(-1500)}`);
}

// Las dependencias son un enlace: su ruta real queda fuera de la carpeta de trabajo.
const dependencias = realpathSync(join(candidato, "node_modules"));
const deDependencias = (ruta) => resolve(carpeta, ruta).startsWith(`${dependencias}/`);

try {
  if (existsSync(salida) && readdirSync(salida).length) throw new Error(`${salida} no está vacía`);
  for (const parte of ["src", "publico", "package.json"]) cpSync(join(candidato, parte), join(carpeta, parte), { recursive: true, verbatimSymlinks: true });
  symlinkSync(dependencias, join(carpeta, "node_modules"));
  mkdirSync(join(carpeta, "herramientas"));
  for (const parte of ["herramientas/construir.js", "wrangler.json"]) cpSync(join(base, parte), join(carpeta, parte));

  correr("No se construye", "herramientas/construir.js");
  correr("No se une el código", wrangler, "deploy", "--dry-run", "--outdir", "unido", "--metafile", "unido/partes.json", "--config", "wrangler.json");
  // Lo dice quien une el código, no una búsqueda de texto: aquí no hay forma de disimular un import.
  const ajenas = Object.keys(leerJson(carpeta, "unido/partes.json").inputs).filter((r) => !/^(src|node_modules)\//.test(r) && !deDependencias(r));
  if (ajenas.length) throw new Error(`El código usa archivos de fuera de src/ y sus dependencias: ${ajenas.join(", ")}`);
  const partes = readdirSync(join(carpeta, "unido")).filter((a) => !["README.md", "partes.json"].includes(a) && !a.endsWith(".map"));
  if (partes.join() !== "index.js") throw new Error(`El código no cabe en un solo archivo: ${partes.join(", ")}`);

  mkdirSync(salida, { recursive: true });
  cpSync(join(carpeta, "unido/index.js"), join(salida, "index.js"));
  cpSync(join(carpeta, "dist"), join(salida, "estatico"), { recursive: true, verbatimSymlinks: true });
  const config = leerJson(base, "wrangler.json");
  delete config.$schema;
  delete config.build;
  writeFileSync(join(salida, "wrangler.json"), JSON.stringify(
    { ...config, main: "index.js", no_bundle: true, find_additional_modules: false, assets: { ...config.assets, directory: "estatico" } }, null, 2));
  for (const ruta of archivos(salida, { todo: true })) {
    if (!lstatSync(join(salida, ruta)).isFile()) throw new Error(`${ruta} no es un archivo normal`);
  }
  console.log(`Paquete en ${salida}`);
} catch (error) {
  console.log(error.message);
  process.exitCode = 1;
} finally {
  rmSync(carpeta, { recursive: true, force: true });
}
