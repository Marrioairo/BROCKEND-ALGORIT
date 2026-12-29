const NIVELES = ["info", "alerta"];
export const LARGO_MAXIMO = 200;

/** Un aviso para quien visita la web. Lanza si los datos no sirven: vienen de fuera. */
export function crearAviso(datos) {
  const texto = typeof datos?.texto === "string" ? datos.texto.trim() : "";
  if (!texto || texto.length > LARGO_MAXIMO) throw new Error("aviso sin texto o demasiado largo");
  if (!NIVELES.includes(datos.nivel)) throw new Error("nivel de aviso desconocido");
  return Object.freeze({ texto, nivel: datos.nivel });
}
