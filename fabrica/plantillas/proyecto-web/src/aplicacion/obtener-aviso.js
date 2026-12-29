import { crearAviso } from "../dominio/aviso.js";

const RESPALDO = crearAviso({ texto: "Ahora mismo no podemos mostrar los avisos.", nivel: "info" });

/**
 * El aviso vigente. Si la fuente falla, la web sigue funcionando y la respuesta lo dice.
 *
 * @param {import("../puertos/fuente-avisos.js").FuenteAvisos} fuente
 * @param {(error: unknown) => void} informar
 */
export async function obtenerAviso(fuente, informar) {
  try {
    return { ...crearAviso(await fuente.leer()), degradado: false };
  } catch (error) {
    informar(error);
    return { ...RESPALDO, degradado: true };
  }
}
