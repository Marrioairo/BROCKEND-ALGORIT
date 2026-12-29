import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import { After, setWorldConstructor } from "@cucumber/cucumber";

const TIPOS = { html: "text/html; charset=utf-8", js: "text/javascript", css: "text/css", json: "application/json" };

/** Lo que hace Cloudflare con los archivos de dist/. */
const ASSETS = {
  async fetch(peticion) {
    const ruta = new URL(peticion.url).pathname.replace(/\/$/, "/index.html");
    try {
      return new Response(await readFile(join("dist", ruta)), { headers: { "content-type": TIPOS[ruta.split(".").pop()] } });
    } catch {
      return new Response("no existe", { status: 404 });
    }
  },
};

/** Pide a la aplicación en memoria o, si hay AUDITAR_URL, a la que está desplegada ahí. */
class Mundo {
  env = { ASSETS, FUENTE_AVISOS: "", TIEMPO_MAXIMO_MS: "200" };

  async pedir(ruta) {
    if (process.env.AUDITAR_URL) {
      this.respuesta = await fetch(new URL(ruta, process.env.AUDITAR_URL), { signal: AbortSignal.timeout(15_000) });
    } else {
      const { default: aplicacion } = await import("../../src/index.js");
      this.respuesta = await aplicacion.fetch(new Request(new URL(ruta, "http://local")), this.env);
    }
    this.cuerpo = await this.respuesta.text();
  }

  /** Levanta una fuente de avisos de verdad, por HTTP. */
  async levantarFuente(responder) {
    this.fuente = createServer(responder);
    await new Promise((listo) => this.fuente.listen(0, "127.0.0.1", listo));
    this.env.FUENTE_AVISOS = `http://127.0.0.1:${this.fuente.address().port}/`;
  }
}

setWorldConstructor(Mundo);
After(function () {
  this.fuente?.closeAllConnections();
  this.fuente?.close();
});
