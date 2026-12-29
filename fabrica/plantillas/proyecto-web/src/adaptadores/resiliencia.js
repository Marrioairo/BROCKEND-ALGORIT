/** Un fallo que no se arregla repitiendo, como un 404. */
export class FalloDefinitivo extends Error {}

export class CircuitoAbierto extends Error {}

const esperar = (ms) => new Promise((listo) => setTimeout(listo, ms));

/**
 * Protege una operación de red: tiempo máximo por intento, reintentos con espera creciente y
 * cortacircuitos, que deja de insistir un rato cuando el otro lado está caído.
 *
 * El estado vive en memoria: en Cloudflare cada instancia lleva su propia cuenta.
 * Reintenta solo operaciones que se puedan repetir sin efectos, como una lectura.
 *
 * @param {(señal: AbortSignal) => Promise<unknown>} operacion
 */
export function resistente(operacion, opciones = {}) {
  const { tiempoMs = 2000, intentos = 3, esperaMs = 100, fallosParaAbrir = 5, reabrirMs = 30_000,
    reloj = Date.now, dormir = esperar } = opciones;
  let fallos = 0;
  let abiertoHasta = 0;

  async function intentar() {
    let ultimo;
    for (let i = 0; i < intentos; i++) {
      if (i > 0) await dormir(esperaMs * 2 ** (i - 1));
      try {
        return await operacion(AbortSignal.timeout(tiempoMs));
      } catch (error) {
        if (error instanceof FalloDefinitivo) throw error;
        ultimo = error;
      }
    }
    throw ultimo;
  }

  return async () => {
    if (reloj() < abiertoHasta) throw new CircuitoAbierto("la fuente falla; no se insiste por ahora");
    try {
      const resultado = await intentar();
      fallos = 0;
      return resultado;
    } catch (error) {
      if (++fallos >= fallosParaAbrir) abiertoHasta = reloj() + reabrirMs;
      throw error;
    }
  };
}
