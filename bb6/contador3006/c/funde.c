/* funde.c: corre la tabla de 3006 desde cinta vacia en dos estados iniciales (A = 3006, C = gemela 75404 renombrada)
 * y busca una configuracion comun en los registros E (cabeza en celda nueva a la derecha, estado E, leyendo 0).
 * uso: funde PASOS */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define N (1 << 22)
#ifndef Q0B
#define Q0B 2
#endif
static const char *T = "1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---";
typedef struct { unsigned char *c; long h, lo, hi, paso; int q; } Run;
static void ini(Run *r, int q) { r->c = calloc(N, 1); r->h = r->lo = r->hi = N / 2; r->q = q; r->paso = 0; }
/* avanza hasta el siguiente registro E; devuelve 0 si para o se sale */
static int sig(Run *r, long max) {
  while (r->paso < max) {
    const char *g = T + 7 * r->q + 3 * r->c[r->h]; if (*g == '-') { printf("PARA paso %ld (q0=%c)\n", r->paso, 'A'); return 0; }
    r->c[r->h] = (unsigned char)(*g - '0'); r->h += g[1] == 'R' ? 1 : -1; r->q = g[2] - 'A'; r->paso++;
    if (r->h < 2 || r->h > N - 2) return 0;
    if (r->h < r->lo) r->lo = r->h;
    if (r->h > r->hi) { r->hi = r->h; if (r->q == 4 && !r->c[r->h] && r->c[r->h - 1]) return 1; }
  }
  return 0;
}
/* firma: celdas desde el primer 1 hasta la cabeza */
static unsigned long long firma(Run *r, long *ini_, long *lon) {
  long i = r->lo; while (i < r->h && !r->c[i]) i++;
  unsigned long long f = 1469598103934665603ull, g = 88172645463325252ull;
  for (long k = i; k < r->h; k++) { f = (f ^ r->c[k]) * 1099511628211ull; g = (g ^ (r->c[k] + 7u)) * 0x9E3779B97F4A7C15ull; g ^= g >> 29; }
  f ^= g * 31; /* dos hashes mezclados; la coincidencia se confirma despues resimulando */
  *ini_ = i; *lon = r->h - i; return f;
}
int main(int argc, char **argv) {
  long max = atol(argv[1]); Run a, b; ini(&a, 0); ini(&b, Q0B);
  /* registros de la gemela en una tabla hash: firma -> (paso, longitud, inicio) */
  long cap = 1 << 22; unsigned long long *hf = calloc(cap, 8); long *hp = calloc(cap, 8), *hl = calloc(cap, 8), *hi = calloc(cap, 8), nb = 0;
  while (sig(&b, max)) { long i0, l; unsigned long long f = firma(&b, &i0, &l); long k = f & (cap - 1); while (hf[k]) k = (k + 1) & (cap - 1); hf[k] = f; hp[k] = b.paso; hl[k] = l; hi[k] = i0; nb++; if (nb > cap / 2) break; }
  printf("gemela (desde C): %ld registros E hasta el paso %ld\n", nb, b.paso);
  long na = 0;
  while (sig(&a, max)) { na++; long i0, l; unsigned long long f = firma(&a, &i0, &l); long k = f & (cap - 1);
    while (hf[k]) { if (hf[k] == f && hl[k] == l) {
        Run c; ini(&c, Q0B); while (c.paso < hp[k] && sig(&c, hp[k])) ;
        long j0, l2; firma(&c, &j0, &l2);
        int igual = c.paso == hp[k] && l2 == l && !memcmp(a.c + i0, c.c + j0, (size_t)l);
        printf("%s: 3006 en el paso %ld (registro %ld) = gemela en el paso %ld; longitud %ld celdas\n", igual ? "COINCIDEN (comprobado celda a celda)" : "falso positivo del hash", a.paso, na, hp[k], l);
        if (igual) return 0; }
      k = (k + 1) & (cap - 1); } }
  printf("3006 (desde A): %ld registros E hasta el paso %ld; ninguna coincidencia\n", na, a.paso); return 0;
}
