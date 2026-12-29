import { lstatSync, readdirSync, readFileSync, readlinkSync } from "node:fs";
import { join } from "node:path";

const GENERADO = new Set(["node_modules", "dist", ".wrangler"]);

export const leer = (carpeta, ruta) => readFileSync(join(carpeta, ruta), "utf8");
export const leerJson = (carpeta, ruta) => JSON.parse(leer(carpeta, ruta));

/**
 * Archivos de la carpeta, con `/`. Sin lo generado, salvo que se pida todo: en un cambio recién bajado,
 * antes de instalar nada, esas carpetas solo pueden estar porque alguien las subió.
 */
export function archivos(carpeta, { todo = false } = {}, dentro = "") {
  return readdirSync(join(carpeta, dentro), { withFileTypes: true }).flatMap((e) => {
    const ruta = dentro ? `${dentro}/${e.name}` : e.name;
    if (!dentro && (e.name === ".git" || (!todo && GENERADO.has(e.name)))) return [];
    return e.isDirectory() ? archivos(carpeta, { todo }, ruta) : [ruta];
  }).sort();
}

/** Patrones como los de .fabrica/config.json: `*` incluye subcarpetas. */
export function coincide(ruta, patrones) {
  return patrones.some((p) => new RegExp(`^${p.split("*").map((t) => t.replace(/[.+?^${}()|[\]\\]/g, "\\$&")).join(".*")}$`, "s").test(ruta));
}

function contenido(carpeta, ruta) {
  const datos = lstatSync(join(carpeta, ruta));
  if (datos.isSymbolicLink()) return `enlace a ${readlinkSync(join(carpeta, ruta))}`;
  return `${datos.mode & 0o111 ? "x" : "-"}${readFileSync(join(carpeta, ruta)).toString("base64")}`;
}

/** Qué cambia de `base` a `candidato`. */
export function comparar(base, candidato, opciones) {
  const antes = new Set(archivos(base, opciones));
  const ahora = new Set(archivos(candidato, opciones));
  return {
    nuevos: [...ahora].filter((r) => !antes.has(r)),
    borrados: [...antes].filter((r) => !ahora.has(r)),
    modificados: [...ahora].filter((r) => antes.has(r) && contenido(base, r) !== contenido(candidato, r)),
  };
}

/** Lee `--nombre valor` de la línea de comandos. */
export function opciones(argumentos, ...obligatorias) {
  const r = {};
  for (let i = 0; i < argumentos.length; i += 2) r[argumentos[i].replace(/^--/, "")] = argumentos[i + 1];
  for (const [o, valor] of Object.entries(r)) if (!valor) throw new Error(`--${o} está vacío`);
  for (const o of obligatorias) if (!r[o]) throw new Error(`falta --${o}`);
  return r;
}
