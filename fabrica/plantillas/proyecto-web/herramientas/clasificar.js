/**
 * Decide si un cambio es de bajo riesgo o lo tiene que mirar una persona.
 *
 *   node clasificar.js --base CARPETA --candidato CARPETA
 *
 * Las dos carpetas van recién bajadas, sin instalar nada. Piloto: el único cambio de bajo riesgo es
 * corregir textos de la web, como una errata. Ante la duda, una persona.
 */
import { lstatSync, realpathSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { coincide, comparar, leer, leerJson, opciones } from "./arbol.js";

const TEXTOS = "publico/textos.json";
const LETRAS_MAXIMAS = 12;
// Cambian lo que se promete aunque sean pocas letras. La lista no es completa: por eso el piloto solo observa.
const DELICADAS = /^(no|ni|sin|nunca|jamás|nada|solo|siempre|todos?|todas?|gratis|gratuit\p{L}*|precios?|euros?|dólar(es)?|pesos?|uno|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|quince|veinte|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|cien\p{L}*|mil\p{L}*|abiert\p{L}*|cerrad\p{L}*|lunes|martes|miércoles|jueves|viernes|sábados?|domingos?|garant\p{L}*|obligator\p{L}*)$/iu;

const cifras = (t) => t.match(/\p{N}+/gu)?.join(" ") ?? "";
const palabras = (t) => t.match(/\p{L}+/gu) ?? [];

/** Letras que hay que quitar, poner o cambiar para pasar de un texto a otro. */
function distancia(a, b) {
  let fila = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const nueva = [i];
    for (let j = 1; j <= b.length; j++) nueva[j] = Math.min(fila[j] + 1, nueva[j - 1] + 1, fila[j - 1] + (a[i - 1] !== b[j - 1]));
    fila = nueva;
  }
  return fila[b.length];
}

function motivoContraTexto(clave, antes, ahora) {
  if (typeof ahora !== "string" || !ahora.trim()) return "queda vacío";
  if (clave.startsWith("legal")) return "es un texto legal";
  if (cifras(ahora) !== cifras(antes)) return "cambia una cifra: puede ser un precio, una fecha o un teléfono";
  if (/[<>{}@$€£\\/]|\p{L}[.:]\p{L}|\p{C}/u.test(ahora)) return "lleva un enlace, un correo, un precio, código o caracteres invisibles";
  if (ahora.length > 2000 || distancia(antes, ahora) > LETRAS_MAXIMAS) return "cambia demasiado para ser una corrección";
  // Una errata retoca palabras; cambiar una por otra, quitarla o añadirla puede cambiar lo que se dice.
  const [viejas, nuevas] = [palabras(antes), palabras(ahora)];
  if (viejas.length !== nuevas.length) return "añade o quita palabras";
  for (const [i, vieja] of viejas.entries()) {
    if (vieja === nuevas[i]) continue;
    if (DELICADAS.test(vieja) || DELICADAS.test(nuevas[i])) return "cambia una palabra que altera lo que se promete";
    if (distancia(vieja, nuevas[i]) > (vieja.length > 4 ? 2 : 1)) return "cambia una palabra por otra";
  }
  return null;
}

function motivoContraTextos(base, candidato) {
  const modo = (carpeta) => lstatSync(join(carpeta, TEXTOS)).mode;
  if (modo(base) !== modo(candidato)) return "textos.json ya no es un archivo normal";
  const antes = leerJson(base, TEXTOS);
  let ahora;
  try {
    ahora = JSON.parse(leer(candidato, TEXTOS));
  } catch {
    return "textos.json no es JSON válido";
  }
  if (JSON.stringify(Object.keys(antes)) !== JSON.stringify(Object.keys(ahora ?? {}))) return "añade, quita o reordena textos";
  for (const [clave, texto] of Object.entries(ahora)) {
    const motivo = texto === antes[clave] ? null : motivoContraTexto(clave, antes[clave], texto);
    if (motivo) return `«${clave}» ${motivo}`;
  }
  return null;
}

export function clasificar(base, candidato) {
  const cambios = comparar(base, candidato, { todo: true });
  const rutas = [...cambios.nuevos, ...cambios.borrados, ...cambios.modificados];
  if (!rutas.length) return { clase: "persona", motivo: "no cambia ningún archivo" };
  const { protegido = [] } = leerJson(base, ".fabrica/config.json");
  if (rutas.some((r) => coincide(r, protegido))) return { clase: "persona", motivo: "cambia escenarios, reglas o controles" };
  if (rutas.length > 1 || cambios.modificados[0] !== TEXTOS) return { clase: "persona", motivo: "cambia algo más que los textos de la web" };
  const motivo = motivoContraTextos(base, candidato);
  return motivo ? { clase: "persona", motivo } : { clase: "textos", motivo: "solo corrige textos de la web" };
}

if (import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const { base, candidato } = opciones(process.argv.slice(2), "base", "candidato");
  console.log(JSON.stringify(clasificar(base, candidato)));
}
