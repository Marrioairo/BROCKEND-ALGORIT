import { fuenteHttp } from "./adaptadores/fuente-http.js";
import { obtenerAviso } from "./aplicacion/obtener-aviso.js";

const CABECERAS = { "cache-control": "no-store", "x-content-type-options": "nosniff" };

export default {
  async fetch(peticion, env) {
    const { pathname } = new URL(peticion.url);
    if (!pathname.startsWith("/api/")) return env.ASSETS.fetch(peticion);
    if (pathname !== "/api/aviso") return Response.json({ error: "no existe" }, { status: 404, headers: CABECERAS });
    if (peticion.method !== "GET") {
      return Response.json({ error: "método no admitido" }, { status: 405, headers: { ...CABECERAS, allow: "GET" } });
    }
    const fuente = fuenteHttp(env.FUENTE_AVISOS, { tiempoMs: Number(env.TIEMPO_MAXIMO_MS) || 2000 });
    const aviso = await obtenerAviso(fuente, (error) => console.error("avisos:", error.message));
    return Response.json(aviso, { headers: CABECERAS });
  },
};
