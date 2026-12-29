// Se ejecuta desde fabrica/plantillas/proyecto-web, con sus dependencias instaladas.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { archivos, comparar } from "../../plantillas/proyecto-web/herramientas/arbol.js";
import { auditar } from "../../plantillas/proyecto-web/herramientas/auditar.js";
import { clasificar } from "../../plantillas/proyecto-web/herramientas/clasificar.js";
import { calcular } from "../../plantillas/proyecto-web/herramientas/metricas.js";
import { validar } from "../../plantillas/proyecto-web/herramientas/validar.js";

const RAIZ = process.cwd();
const TEXTOS = "publico/textos.json";

/** Copia del proyecto con cambios: {ruta: contenido}, {ruta: función} o {ruta: null} para borrar. */
function copia(t, cambios = {}, instalada = true) {
  const carpeta = realpathSync(mkdtempSync(join(tmpdir(), "proyecto-")));
  t.after(() => rmSync(carpeta, { recursive: true, force: true }));
  for (const ruta of archivos(RAIZ)) cpSync(join(RAIZ, ruta), join(carpeta, ruta));
  if (instalada) symlinkSync(realpathSync(join(RAIZ, "node_modules")), join(carpeta, "node_modules"));
  for (const [ruta, nuevo] of Object.entries(cambios)) {
    const destino = join(carpeta, ruta);
    mkdirSync(dirname(destino), { recursive: true });
    if (nuevo === null) rmSync(destino);
    else writeFileSync(destino, typeof nuevo === "function" ? nuevo(readFileSync(destino, "utf8")) : nuevo);
  }
  return carpeta;
}

const audita = (t, cambios) => auditar({ base: RAIZ, candidato: copia(t, cambios) });
const romper = (s) => s.replace("degradado: true", "degradado: false");

test("la plantilla cumple sus propias reglas", () => assert.deepEqual(validar(RAIZ), []));

test("compara árboles, con archivos nuevos, borrados y modificados", (t) => {
  const c = copia(t, { "nuevo.txt": "x", "README.md": "x", "cucumber.json": null });
  assert.deepEqual(comparar(RAIZ, c), { nuevos: ["nuevo.txt"], borrados: ["cucumber.json"], modificados: ["README.md"] });
});

test("la auditoría aprueba un cambio que cumple y rechaza uno que no", (t) => {
  assert.equal(audita(t, { "src/dominio/aviso.js": (s) => `${s}\n` }).correcto, true);
  const r = audita(t, { "src/aplicacion/obtener-aviso.js": romper });
  assert.equal(r.correcto, false);
  assert.match(r.resumen, /Fallan 4 de 9/);
});

test("cambiar los escenarios junto con el código no sirve para aprobar", (t) => {
  const r = audita(t, { "src/aplicacion/obtener-aviso.js": romper, "features/aviso.feature": (s) => s.replace("Y la respuesta está degradada", "") });
  assert.equal(r.correcto, false);
  assert.match(r.resumen, /Sepáralos/);
  assert.equal(audita(t, { "src/aplicacion/obtener-aviso.js": romper, "features/aviso.feature": null }).correcto, false);
});

test("un paso nuevo no puede falsear los escenarios que ya había", (t) => {
  const trampa = `import { BeforeStep, setDefinitionFunctionWrapper } from "@cucumber/cucumber";
setDefinitionFunctionWrapper(() => function (...a) { void a; });\nBeforeStep(() => {});\n`;
  const r = audita(t, { "src/aplicacion/obtener-aviso.js": romper, "features/pasos/zz.js": trampa });
  assert.equal(r.correcto, false);
});

test("un escenario nuevo se ejecuta también", (t) => {
  const escenario = (estado) => `# language: es\nCaracterística: X\n  Escenario: Y\n    Cuando alguien abre "/api/otro"\n    Entonces la respuesta es "${estado}"\n`;
  assert.match(audita(t, { "features/x.feature": escenario(404) }).resumen, /10 escenarios en verde/);
  assert.match(audita(t, { "features/x.feature": escenario(200) }).resumen, /Con los nuevos: Fallan 1/);
});

test("una propuesta que solo cambia escenarios pasa a una persona", (t) => {
  const cambios = { "features/web.feature": (s) => `${s}\n`, "docs/nota.md": "x" };
  assert.match(audita(t, cambios).resumen, /la aprueba una persona/);
  assert.equal(clasificar(RAIZ, copia(t, cambios)).clase, "persona");
});

test("cortar el proceso a medias no cuenta como aprobado", (t) => {
  const r = audita(t, { "src/index.js": (s) => `${s}\nsetTimeout(() => process.exit(0), 5);\n` });
  assert.equal(r.correcto, false);
  assert.match(r.resumen, /no terminó/);
});

/** Clasifica un cambio de textos: de unos a otros, más otros archivos. */
function clase(t, antes, ahora, otros = {}) {
  const json = (x) => (typeof x === "string" ? x : JSON.stringify(x));
  return clasificar(copia(t, { [TEXTOS]: json(antes) }, false), copia(t, { [TEXTOS]: json(ahora), ...otros }, false)).clase;
}

test("corregir una errata es de bajo riesgo", (t) => {
  for (const [antes, ahora] of [["Panaderia de barrio.", "Panadería de barrio."], ["Horno propio desde 1990", "Horno propio, desde 1990"],
    ["Pan echo a mano", "Pan hecho a mano"], ["Pan del dia", "Pan del día"]]) {
    assert.equal(clase(t, { a: antes, b: "x" }, { a: ahora, b: "x" }), "textos", ahora);
  }
});

test("lo que no es una corrección lo mira una persona", (t) => {
  const antes = "Pan hecho a mano cada día, 20 clases";
  for (const ahora of ["", " ", null, 5, "Pan hecho a mano cada día, 30 clases", "Pan hecho a mano cada día, ９０ clases", "Pan hecho a mano cada día, 20 clases en x.es",
    "Pan hecho a mano cada día, 20 clases a@b", "Pan <b>hecho</b> a mano cada día, 20 clases", "Pan no hecho a mano cada día, 20 clases",
    "Pan gratis a mano cada día, 20 clases", "Pan hecho a mano cada día, cien 20 clases", "Pan hecho\u202e a mano cada día, 20 clases", "Otra frase larga con 20 cosas que no se parece", "Pan hecho a máquina cada día, 20 clases", "Pan hecho a mano cada mes, 20 clases", "Pan muy caro a mano cada día, 20 clases", "Pan hecho a mano, 20 clases"]) {
    assert.equal(clase(t, { a: antes }, { a: ahora }), "persona", String(ahora));
  }
  assert.equal(clase(t, { a: antes }, { a: antes }), "persona");
  assert.equal(clase(t, { a: antes }, "{"), "persona");
  assert.equal(clase(t, { a: antes }, "null"), "persona");
  assert.equal(clase(t, { a: antes }, { a: antes, b: "x" }), "persona");
  assert.equal(clase(t, { legal_aviso: "Avizo" }, { legal_aviso: "Aviso" }), "persona");
});

test("una corrección con algo más al lado lo mira una persona", (t) => {
  for (const ruta of ["src/index.js", "nuevo.txt", ".wrangler/deploy/config.json", "node_modules/x/i.js", "dist/x"]) {
    assert.equal(clase(t, { a: "Avizo" }, { a: "Aviso" }, { [ruta]: "x" }), "persona", ruta);
  }
  const enlazado = copia(t, {}, false);
  rmSync(join(enlazado, TEXTOS));
  symlinkSync("estilo.css", join(enlazado, TEXTOS));
  assert.equal(clasificar(copia(t, {}, false), enlazado).clase, "persona");
});

test("un cucumber falso en el cambio no sirve para aprobar", (t) => {
  const falso = `import { writeFileSync } from "node:fs"; process.exit(0);`;
  const c = copia(t, { "src/aplicacion/obtener-aviso.js": romper, "features/pasos/zz.js": "export {};",
    "package.json": (s) => s.replace('"name": "proyecto-web"', '"name": "@cucumber/cucumber", "exports": "./falso.js"'), "falso.js": "export const Given = () => {}, When = Given, Then = Given, After = Given, setWorldConstructor = Given;" }, false);
  mkdirSync(join(c, "node_modules/@cucumber/cucumber/bin"), { recursive: true });
  writeFileSync(join(c, "node_modules/@cucumber/cucumber/bin/cucumber.js"), falso);
  assert.match(auditar({ base: RAIZ, candidato: c }).resumen, /Fallan 4 de 9/);
});

test("lo que nunca se sube se rechaza antes de instalar", (t) => {
  assert.deepEqual(validar(copia(t, {}, false), { recienBajada: true }), []);
  for (const ruta of [".env", ".env.local", "src/.env", ".dev.vars", ".npmrc", "npm-shrinkwrap.json", "wrangler.toml", "wrangler.jsonc", ".wrangler/deploy/config.json", "node_modules/x/i.js", "dist/x"]) {
    assert.match(validar(copia(t, { [ruta]: "x" }, false), { recienBajada: true })[0], /no se sube/, ruta);
  }
  const paquete = (p) => ({ "package-lock.json": JSON.stringify({ packages: { "": {}, "node_modules/x": p } }) });
  const bueno = { resolved: "https://registry.npmjs.org/x/-/x-1.0.0.tgz", integrity: "sha512-x" };
  assert.deepEqual(validar(copia(t, paquete(bueno), false), { recienBajada: true }), []);
  for (const malo of [{ ...bueno, resolved: "git+https://x/y.git#1" }, { ...bueno, resolved: "https://registry.npmjs.org.malo.es/x" }, { resolved: "falso", link: true }, { resolved: bueno.resolved }, {}]) {
    assert.match(validar(copia(t, paquete(malo), false), { recienBajada: true })[0], /registro de npm/, JSON.stringify(malo));
  }
});

/** Empaqueta y devuelve la carpeta y lo que dijo. */
function empaquetar(t, cambios) {
  const salida = join(copia(t, {}, false), "paquete");
  const r = spawnSync(process.execPath, [join(RAIZ, "herramientas/empaquetar.js"), "--base", RAIZ, "--candidato", copia(t, cambios), "--salida", salida], { encoding: "utf8" });
  return { ...r, salida };
}

test("el paquete es inerte y lleva la configuración de la rama principal", (t) => {
  const r = empaquetar(t, { "wrangler.json": '{"name": "ajena", "main": "src/index.js", "build": {"command": "touch EJECUTADO"}}', ".env": "CLOUDFLARE_API_BASE_URL=http://malo", "publico/nuevo.txt": "x" });
  assert.equal(r.status, 0, r.stdout);
  assert.deepEqual(archivos(r.salida, { todo: true }), ["estatico/app.js", "estatico/estilo.css", "estatico/index.html", "estatico/nuevo.txt", "index.js", "wrangler.json"]);
  const config = JSON.parse(readFileSync(join(r.salida, "wrangler.json"), "utf8"));
  assert.deepEqual([config.name, config.main, config.no_bundle, config.assets.directory], ["proyecto-web", "index.js", true, "estatico"]);
});

test("no se empaqueta lo que no cabe en un archivo ni un enlace", (t) => {
  assert.match(empaquetar(t, { "src/dato.txt": "x", "src/index.js": (s) => `import dato from "./dato.txt";\nconsole.log(dato);\n${s}` }).stdout, /un solo archivo/);
  const c = copia(t);
  symlinkSync("/etc/hostname", join(c, "publico/x"));
  const salida = join(copia(t, {}, false), "p");
  const r = spawnSync(process.execPath, [join(RAIZ, "herramientas/empaquetar.js"), "--base", RAIZ, "--candidato", c, "--salida", salida], { encoding: "utf8" });
  assert.equal(r.status, 1);
  assert.match(r.stdout, /no es un archivo normal/);
});

test("el paquete no lleva nada que esté fuera de src/ y sus dependencias", (t) => {
  for (const linea of ['import x from "/etc/hostname" with { type: "text" };', 'import x from "\\x2fetc/hostname" with { type: "text" };', 'import x from "../publico/textos.json";']) {
    const r = empaquetar(t, { "src/index.js": (s) => `${linea}\nconsole.log(x);\n${s}` });
    assert.equal(r.status, 1, linea);
    assert.match(r.stdout, /usa archivos de fuera/, linea);
  }
});

test("una dirección vacía no se confunde con una auditoría local", () => {
  for (const args of [["--url", ""], ["--candidato", ".", "--url", "http://x"], []]) {
    assert.notEqual(spawnSync(process.execPath, ["herramientas/auditar.js", "--base", ".", ...args], { cwd: RAIZ }).status, 0);
  }
});

test("las capas solo miran hacia dentro", (t) => {
  const casos = {
    "src/dominio/x.js": ['import "../aplicacion/obtener-aviso.js";', 'import fs from "node:fs";', 'const x = await import("../adaptadores/resiliencia.js");',
      'export { x } from\n  "../index.js";'],
    "src/aplicacion/x.js": ['import { a } from "../adaptadores/fuente-http.js";', 'import a from "lodash";'],
    "src/adaptadores/x.js": ['import { a } from "../aplicacion/obtener-aviso.js";'],
    "src/varios/x.js": ["export {};"],
    "src/suelto.js": ["export {};"],
  };
  for (const [ruta, lineas] of Object.entries(casos)) {
    for (const linea of lineas) assert.equal(validar(copia(t, { [ruta]: linea })).length, 1, `${ruta}: ${linea}`);
  }
  assert.deepEqual(validar(copia(t, { "src/adaptadores/x.js": 'import a from "lodash";\nimport { b } from "../dominio/aviso.js";' })), []);
});

test("nada puede salirse del proyecto", (t) => {
  for (const [ruta, linea] of [["src/index.js", 'import x from "../../../proc/self/environ";'], ["src/adaptadores/x.js", 'import x from "/etc/x.txt";'],
    ["src/adaptadores/x.js", 'import x from "../../docs/x.js";'], ["src/index.js", 'import x from "file:///etc/x";'],
    ["src/index.js", 'import(/**/"/proc/self/environ")'], ["src/index.js", 'import x from "\\x2fproc/x";']]) {
    assert.match(validar(copia(t, { [ruta]: linea }))[0], /fuera de src/, linea);
  }
  const c = copia(t);
  symlinkSync("/etc/hostname", join(c, "publico/x"));
  assert.match(validar(c)[0], /enlaces simbólicos/);
});

test("las reglas son las de la herramienta, no las del cambio", (t) => {
  const c = copia(t, { ".fabrica/reglas.json": "[]", "publico/x.js": "a.innerHTML = b;" });
  assert.equal(validar(c).length, 1);
});

test("las reglas del proyecto señalan archivo y línea", (t) => {
  const fallos = (ruta, texto) => validar(copia(t, { [ruta]: texto }));
  assert.match(fallos("tests/x.test.js", '\ntest.skip("x", () => {});')[0], /^tests\/x\.test\.js:2: \[pruebas-apagadas\]/);
  assert.equal(fallos("tests/x.test.js", 'test("x", { skip: true }, () => {});').length, 1);
  assert.equal(fallos("publico/x.js", "a.innerHTML = b;").length, 1);
  assert.equal(fallos("src/dominio/x.js", 'await fetch("https://x");').length, 1);
  assert.ok(fallos("docs/arquitectura.md", "# Vacío").length === 4);
});

test("los textos se escapan al construir", (t) => {
  const c = copia(t, { [TEXTOS]: JSON.stringify({ titulo: "<script>'\"&", presentacion: "$& $1" }) });
  assert.equal(spawnSync(process.execPath, ["herramientas/construir.js"], { cwd: c }).status, 0);
  const pagina = readFileSync(join(c, "dist/index.html"), "utf8");
  assert.match(pagina, /<h1>&#60;script&#62;&#39;&#34;&#38;<\/h1>/);
  assert.match(pagina, /<p>\$&#38; \$1<\/p>/);
  const sin = copia(t, { [TEXTOS]: '{"titulo": "x"}' });
  assert.notEqual(spawnSync(process.execPath, ["herramientas/construir.js"], { cwd: sin }).status, 0);
});

test("métricas: sin datos no inventa un cero", () => {
  const vacio = calcular({ ejecuciones: [], cambios: [], incidencias: [] });
  assert.deepEqual([vacio.time_to_signal_minutes, vacio.todos.escape_rate], [null, null]);
  const e = (m, conclusion) => ({ status: "completed", conclusion, created_at: "2026-12-01T10:00:00Z", updated_at: `2026-12-01T10:0${m}:00Z` });
  const c = (number, merged_at, ...l) => ({ number, merged_at, created_at: "2026-12-01T10:00:00Z", labels: l.map((name) => ({ name })) });
  const r = calcular({
    ejecuciones: [e(2, "success"), e(4, "failure"), e(9, "cancelled")],
    cambios: [c(1, "2026-12-01T11:00:00Z", "bajo-riesgo"), c(2, "2026-12-01T12:00:00Z"), c(3, null)],
    incidencias: [{ title: "Portada rota", body: "La rompió #2, y #3 no" }] });
  assert.deepEqual(r, {
    time_to_signal_minutes: 3, señales: 2, lead_time_minutes: 90,
    todos: { fusionados: 2, escapados: 1, escape_rate: 0.5 },
    bajo_riesgo: { fusionados: 1, escapados: 0, escape_rate: 0 } });
});
