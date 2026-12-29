import assert from "node:assert/strict";
import { Given, Then, When } from "@cucumber/cucumber";

const enviar = (texto, nivel) => (_, r) => r.end(JSON.stringify({ texto, nivel }));

Given("una fuente de avisos que responde {string} con nivel {string}", function (texto, nivel) {
  return this.levantarFuente(enviar(texto, nivel));
});
Given("una fuente de avisos que no existe", async function () {
  await this.levantarFuente(() => {});
  await new Promise((listo) => this.fuente.close(listo));
});
Given("una fuente de avisos que responde con error", function () {
  return this.levantarFuente((_, r) => r.writeHead(500).end());
});
Given("una fuente de avisos que no contesta a tiempo", function () {
  return this.levantarFuente(() => {});
});
Given("una fuente de avisos que envía datos que no sirven", function () {
  return this.levantarFuente(enviar("", "urgentísimo"));
});
Given("una fuente de avisos que falla una vez y luego responde {string}", function (texto) {
  let veces = 0;
  return this.levantarFuente((p, r) => (veces++ ? enviar(texto, "info")(p, r) : r.writeHead(503).end()));
});

When("alguien pide el aviso", function () {
  return this.pedir("/api/aviso");
});
When("alguien abre {string}", function (ruta) {
  return this.pedir(ruta);
});

Then("recibe {string} con nivel {string}", function (texto, nivel) {
  const aviso = JSON.parse(this.cuerpo);
  assert.deepEqual([aviso.texto, aviso.nivel], [texto, nivel]);
});
Then("recibe el aviso de respaldo", function () {
  assert.equal(this.respuesta.status, 200);
  assert.match(JSON.parse(this.cuerpo).texto, /no podemos mostrar los avisos/);
});
Then("la respuesta está degradada", function () {
  assert.equal(JSON.parse(this.cuerpo).degradado, true);
});
Then("la respuesta no está degradada", function () {
  assert.equal(JSON.parse(this.cuerpo).degradado, false);
});
Then("la respuesta es correcta", function () {
  assert.equal(this.respuesta.status, 200, this.cuerpo.slice(0, 200));
});
Then("la respuesta es {string}", function (estado) {
  assert.equal(this.respuesta.status, Number(estado));
});
Then("la página tiene un título y un encabezado con texto", function () {
  assert.match(this.cuerpo, /<title>[^<{]*\S[^<{]*<\/title>/);
  assert.match(this.cuerpo, /<h1[^>]*>[^<{]*\S[^<{]*<\/h1>/);
});
