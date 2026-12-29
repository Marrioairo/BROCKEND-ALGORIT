import assert from "node:assert/strict";
import { createServer } from "node:http";
import { test } from "node:test";
import { fuenteHttp } from "../src/adaptadores/fuente-http.js";
import { CircuitoAbierto, FalloDefinitivo, resistente } from "../src/adaptadores/resiliencia.js";
import { obtenerAviso } from "../src/aplicacion/obtener-aviso.js";
import { crearAviso, LARGO_MAXIMO } from "../src/dominio/aviso.js";

test("un aviso solo admite texto y nivel conocidos", () => {
  assert.deepEqual(crearAviso({ texto: " hola ", nivel: "info", otro: 1 }), { texto: "hola", nivel: "info" });
  for (const malo of [null, undefined, {}, { texto: "  ", nivel: "info" }, { texto: "x", nivel: "grave" },
    { texto: "x".repeat(LARGO_MAXIMO + 1), nivel: "info" }, { texto: ["x"], nivel: "info" }]) {
    assert.throws(() => crearAviso(malo), JSON.stringify(malo));
  }
});

test("si la fuente falla, avisa del error y responde degradado", async () => {
  const errores = [];
  const r = await obtenerAviso({ leer: async () => { throw new Error("caída"); } }, (e) => errores.push(e.message));
  assert.equal(r.degradado, true);
  assert.deepEqual(errores, ["caída"]);
});

const rapido = { esperaMs: 1, dormir: async () => {} };

test("reintenta con espera creciente y se rinde", async () => {
  const esperas = [];
  let veces = 0;
  const f = resistente(async () => { veces++; throw new Error("x"); }, { intentos: 4, esperaMs: 10, dormir: async (ms) => esperas.push(ms) });
  await assert.rejects(f(), /x/);
  assert.equal(veces, 4);
  assert.deepEqual(esperas, [10, 20, 40]);
});

test("no repite un fallo definitivo", async () => {
  let veces = 0;
  await assert.rejects(resistente(async () => { veces++; throw new FalloDefinitivo("404"); }, rapido)(), FalloDefinitivo);
  assert.equal(veces, 1);
});

test("el cortacircuitos deja de llamar y se recupera", async () => {
  let ahora = 0;
  let veces = 0;
  let caida = true;
  const f = resistente(async () => { veces++; if (caida) throw new Error("x"); return "bien"; },
    { ...rapido, intentos: 1, fallosParaAbrir: 2, reabrirMs: 100, reloj: () => ahora });
  await assert.rejects(f());
  await assert.rejects(f());
  await assert.rejects(f(), CircuitoAbierto);
  assert.equal(veces, 2);
  ahora = 100;
  await assert.rejects(f(), /x/); // sigue caída: vuelve a abrirse con un solo intento
  await assert.rejects(f(), CircuitoAbierto);
  ahora = 200;
  caida = false;
  assert.equal(await f(), "bien");
  caida = true;
  await assert.rejects(f(), /x/); // la cuenta empezó de cero
  await assert.rejects(f(), /x/);
  await assert.rejects(f(), CircuitoAbierto);
});

test("la fuente HTTP corta por tiempo, por tamaño y ante un 404", async (t) => {
  let veces = 0;
  const servidor = createServer((p, r) => {
    veces++;
    if (p.url === "/lenta") return;
    if (p.url === "/404") return r.writeHead(404).end();
    if (p.url === "/429") return r.writeHead(429).end();
    r.end("x".repeat(20_000));
  });
  await new Promise((listo) => servidor.listen(0, "127.0.0.1", listo));
  t.after(() => { servidor.closeAllConnections(); servidor.close(); });
  const leer = async (ruta) => {
    veces = 0;
    await assert.rejects(fuenteHttp(`http://127.0.0.1:${servidor.address().port}${ruta}`, { ...rapido, tiempoMs: 50 }).leer(), (e) => (leer.error = e, true));
    return [veces, leer.error];
  };
  const [lentas, corte] = await leer("/lenta");
  assert.deepEqual([lentas, corte.name], [3, "TimeoutError"]);
  assert.equal((await leer("/404"))[0], 1);
  assert.equal((await leer("/429"))[0], 3);
  const [grandes, demasiado] = await leer("/grande");
  assert.deepEqual([grandes, demasiado.message], [1, "respuesta demasiado grande"]);
});
