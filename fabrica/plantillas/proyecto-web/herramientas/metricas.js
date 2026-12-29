/**
 * Cuánto tarda en saberse si un cambio sirve y cuántos fallos se escapan.
 *
 *   GITHUB_TOKEN=… node metricas.js --repo dueño/nombre [--dias 30]
 *
 * Un fallo escapado es una incidencia con la etiqueta `escape` que cita el cambio culpable (#12).
 * El cambio de bajo riesgo lleva la etiqueta `bajo-riesgo`, que pone el flujo de auditoría.
 */
import { realpathSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { opciones } from "./arbol.js";

const minutos = (desde, hasta) => (new Date(hasta) - new Date(desde)) / 60_000;

function mediana(valores) {
  if (!valores.length) return null;
  const v = [...valores].sort((a, b) => a - b);
  const m = Math.floor(v.length / 2);
  return Math.round(10 * (v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2)) / 10;
}

export function calcular({ ejecuciones, cambios, incidencias }) {
  const fusionados = cambios.filter((c) => c.merged_at);
  const culpables = new Set(incidencias.flatMap((i) => [...`${i.title} ${i.body ?? ""}`.matchAll(/#(\d+)/g)].map((m) => Number(m[1]))));
  const resumen = (lista) => {
    const escapados = lista.filter((c) => culpables.has(c.number)).length;
    return { fusionados: lista.length, escapados, escape_rate: lista.length ? escapados / lista.length : null };
  };
  const terminadas = ejecuciones.filter((e) => e.status === "completed" && ["success", "failure"].includes(e.conclusion));
  return {
    time_to_signal_minutes: mediana(terminadas.map((e) => minutos(e.created_at, e.updated_at))),
    señales: terminadas.length,
    lead_time_minutes: mediana(fusionados.map((c) => minutos(c.created_at, c.merged_at))),
    todos: resumen(fusionados),
    bajo_riesgo: resumen(fusionados.filter((c) => c.labels.some((e) => e.name === "bajo-riesgo"))),
  };
}

async function descargar(repo, desde) {
  const pedir = async (ruta, campo) => {
    const todo = [];
    for (let pagina = 1; ; pagina++) {
      const r = await fetch(`https://api.github.com/repos/${repo}/${ruta}&per_page=100&page=${pagina}`, {
        headers: { authorization: `Bearer ${process.env.GITHUB_TOKEN}`, accept: "application/vnd.github+json" },
        signal: AbortSignal.timeout(20_000) });
      if (!r.ok) throw new Error(`GitHub respondió ${r.status} a ${ruta}`);
      const datos = await r.json();
      const lista = campo ? datos[campo] : datos;
      todo.push(...lista);
      if (lista.length < 100 || (ruta.includes("sort=updated") && lista.at(-1).updated_at < desde)) return todo;
    }
  };
  const dia = desde.slice(0, 10);
  const [ejecuciones, cambios, incidencias] = await Promise.all([
    pedir(`actions/workflows/auditoria.yml/runs?event=pull_request&created=>=${dia}`, "workflow_runs"),
    pedir("pulls?state=closed&sort=updated&direction=desc"),
    pedir("issues?state=all&labels=escape"),
  ]);
  return { ejecuciones, incidencias, cambios: cambios.filter((c) => c.merged_at >= desde) };
}

if (import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const { repo, dias = "30" } = opciones(process.argv.slice(2), "repo");
  const desde = new Date(Date.now() - Number(dias) * 86_400_000).toISOString();
  console.log(JSON.stringify({ desde, ...calcular(await descargar(repo, desde)) }, null, 2));
}
