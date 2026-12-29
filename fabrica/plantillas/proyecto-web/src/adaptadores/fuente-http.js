import { FalloDefinitivo, resistente } from "./resiliencia.js";

const BYTES_MAXIMOS = 10_000;
const fuentes = new Map(); // una por dirección, para que el cortacircuitos recuerde entre peticiones

async function leerConLimite(respuesta) {
  const trozos = [];
  let total = 0;
  for await (const trozo of respuesta.body ?? []) {
    total += trozo.length;
    if (total > BYTES_MAXIMOS) throw new FalloDefinitivo("respuesta demasiado grande");
    trozos.push(trozo);
  }
  const bytes = new Uint8Array(total);
  let desde = 0;
  for (const trozo of trozos) {
    bytes.set(trozo, desde);
    desde += trozo.length;
  }
  return new TextDecoder().decode(bytes);
}

/** @returns {import("../puertos/fuente-avisos.js").FuenteAvisos} */
export function fuenteHttp(direccion, opciones) {
  if (!fuentes.has(direccion)) {
    fuentes.set(direccion, resistente(async (signal) => {
      if (!direccion) throw new FalloDefinitivo("no hay fuente de avisos configurada");
      const respuesta = await fetch(direccion, { signal, headers: { accept: "application/json" } });
      if (respuesta.status >= 400 && respuesta.status < 500 && respuesta.status !== 429) {
        throw new FalloDefinitivo(`la fuente respondió ${respuesta.status}`);
      }
      if (!respuesta.ok) throw new Error(`la fuente respondió ${respuesta.status}`);
      return JSON.parse(await leerConLimite(respuesta));
    }, opciones));
  }
  return { leer: fuentes.get(direccion) };
}
