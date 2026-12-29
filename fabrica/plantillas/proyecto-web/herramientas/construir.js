/** Genera dist/ a partir de publico/: mete los textos en el HTML, escapados. */
import { cpSync, readFileSync, rmSync, writeFileSync } from "node:fs";

const escapar = (t) => t.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const textos = JSON.parse(readFileSync("publico/textos.json", "utf8"));

rmSync("dist", { recursive: true, force: true });
cpSync("publico", "dist", { recursive: true });
rmSync("dist/textos.json");
const pagina = readFileSync("publico/index.html", "utf8").replace(/\{\{(\w+)\}\}/g, (_, clave) => {
  if (typeof textos[clave] !== "string") throw new Error(`falta el texto «${clave}» en publico/textos.json`);
  return escapar(textos[clave]);
});
writeFileSync("dist/index.html", pagina);
