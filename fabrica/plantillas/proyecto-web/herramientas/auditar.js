/**
 * Pasa los escenarios de aceptación a un cambio.
 *
 *   node auditar.js --base CARPETA --candidato CARPETA
 *   node auditar.js --base CARPETA --url DIRECCIÓN
 *
 * Se usan siempre los escenarios, los pasos y el cucumber de `base`, que es la rama principal: cambiarlos
 * en el candidato no sirve para aprobar. Lo nuevo que traiga el candidato se prueba en otra pasada, para
 * que un paso nuevo no pueda alterar el resultado de los que ya había.
 * Un cambio que solo toca lo protegido o la documentación es una propuesta: la aprueba una persona.
 * Con --url se prueban contra una web desplegada los escenarios sin @local. No ejecuta nada del cambio.
 */
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdtempSync, readFileSync, realpathSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { archivos, coincide, comparar, leerJson, opciones } from "./arbol.js";

/** Lee el informe de cucumber. Un proceso que se corta a medias no deja el final, y no cuenta como aprobado. */
export function leerInforme(texto) {
  const mensajes = texto.split("\n").filter(Boolean).map((l) => JSON.parse(l));
  const nombres = new Map(mensajes.filter((m) => m.pickle).map((m) => [m.pickle.id, `${m.pickle.uri}: ${m.pickle.name}`]));
  const casos = new Map(mensajes.filter((m) => m.testCase).map((m) => [m.testCase.id, nombres.get(m.testCase.pickleId)]));
  const intentos = new Map(mensajes.filter((m) => m.testCaseStarted).map((m) => [m.testCaseStarted.id, m.testCaseStarted.testCaseId]));
  const malos = new Set();
  const hechos = new Set();
  for (const { testStepFinished: p, testCaseFinished: c } of mensajes) {
    if (p && p.testStepResult.status !== "PASSED") malos.add(intentos.get(p.testCaseStartedId));
    if (c) hechos.add(intentos.get(c.testCaseStartedId));
  }
  const fin = mensajes.find((m) => m.testRunFinished)?.testRunFinished;
  return {
    completo: Boolean(fin) && casos.size > 0 && hechos.size === casos.size,
    correcto: fin?.success === true && malos.size === 0,
    total: casos.size,
    fallan: [...malos].map((id) => casos.get(id)),
  };
}

function preparar(base, candidato, protegido, conNuevos) {
  const carpeta = realpathSync(mkdtempSync(join(tmpdir(), "auditoria-")));
  for (const ruta of archivos(candidato).filter((r) => conNuevos || !coincide(r, protegido))) cpSync(join(candidato, ruta), join(carpeta, ruta), { verbatimSymlinks: true });
  for (const ruta of archivos(base).filter((r) => coincide(r, protegido))) {
    rmSync(join(carpeta, ruta), { recursive: true, force: true });
    cpSync(join(base, ruta), join(carpeta, ruta), { verbatimSymlinks: true });
  }
  symlinkSync(realpathSync(join(candidato, "node_modules")), join(carpeta, "node_modules"));
  // Los escenarios tienen sus propias dependencias y su propio package.json: los de la base.
  symlinkSync(realpathSync(join(base, "node_modules")), join(carpeta, "features/node_modules"));
  writeFileSync(join(carpeta, "features/package.json"), '{"type": "module"}');
  return carpeta;
}

/** Construye la web y pasa los escenarios en `carpeta`, que borra al terminar. */
function ejecutar(carpeta, base, url) {
  try {
    const informe = join(carpeta, "informe.ndjson");
    const correr = (...orden) => spawnSync(process.execPath, orden, {
      cwd: carpeta, encoding: "utf8", timeout: 300_000, env: { ...process.env, ...(url && { AUDITAR_URL: url }) } });
    const construido = url ? { status: 0 } : correr("herramientas/construir.js");
    if (construido.status !== 0) return { correcto: false, resumen: `No se construye: ${construido.stderr.slice(-1500)}` };
    const r = correr(join(realpathSync(resolve(base, "node_modules")), "@cucumber/cucumber/bin/cucumber.js"), "--config", "cucumber.json",
      "--format", `message:${informe}`, "--format", "summary", ...(url ? ["--tags", "not @local"] : []));
    const leido = leerInforme(existsSync(informe) ? readFileSync(informe, "utf8") : "");
    if (!leido.completo) return { correcto: false, resumen: `La auditoría no terminó: ${(r.stderr + r.stdout).slice(-1500)}` };
    if (r.status !== 0 || !leido.correcto) {
      return { correcto: false, resumen: `Fallan ${leido.fallan.length} de ${leido.total} escenarios:\n${leido.fallan.join("\n")}\n${r.stdout.slice(-3000)}` };
    }
    return { correcto: true, resumen: `${leido.total} escenarios en verde${url ? ` en ${url}` : ""}.` };
  } finally {
    rmSync(carpeta, { recursive: true, force: true });
  }
}

export function auditar({ base, candidato, url }) {
  const { protegido = [] } = leerJson(base, ".fabrica/config.json");
  if (url) return ejecutar(preparar(base, base, protegido, true), base, url);
  const { nuevos, borrados, modificados } = comparar(base, candidato);
  const tocados = [...borrados, ...modificados].filter((r) => coincide(r, protegido));
  const resto = [...nuevos, ...borrados, ...modificados].filter((r) => !coincide(r, [...protegido, "docs/*", "*.md"]));
  if (tocados.length && resto.length) {
    return { correcto: false, resumen: `Mezcla código con cambios en lo protegido (${tocados.join(", ")}). Sepáralos: primero la propuesta, que aprueba una persona.` };
  }
  if (tocados.length) {
    return { correcto: true, resumen: `Propuesta que cambia lo protegido (${tocados.join(", ")}). No se ejecutaron los escenarios: la aprueba una persona.` };
  }

  const deLaBase = ejecutar(preparar(base, candidato, protegido, false), base);
  if (!deLaBase.correcto || !nuevos.some((r) => coincide(r, ["features/*"]))) return deLaBase;
  const conLoNuevo = ejecutar(preparar(base, candidato, protegido, true), base);
  return conLoNuevo.correcto
    ? { correcto: true, resumen: `Los de la rama principal: ${deLaBase.resumen} Con los nuevos: ${conLoNuevo.resumen}` }
    : { correcto: false, resumen: `Los de la rama principal pasan. Con los nuevos: ${conLoNuevo.resumen}` };
}

if (import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const pedido = opciones(process.argv.slice(2), "base");
  if (!pedido.candidato === !pedido.url) throw new Error("indica --candidato o --url, uno de los dos");
  const { correcto, resumen } = auditar(pedido);
  console.log(resumen);
  process.exitCode = correcto ? 0 : 1;
}
