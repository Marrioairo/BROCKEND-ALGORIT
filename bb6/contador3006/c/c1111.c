/* c1111.c: corre la tabla de 3006 desde una cinta dada (celdas, la cabeza en la celda indicada, estado q) y dice en que
 * pasos aparece 1111 en la cinta, y si para.  uso: c1111 PASOS ESTADO CINTA POS   (CINTA de 0/1; POS indice de la cabeza) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define N (1 << 24)
static const char *T = "1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---";
int main(int c, char **v) {
  long max = atol(v[1]); int q = v[2][0] - 'A'; const char *t = v[3]; long pos = atol(v[4]);
  unsigned char *a = calloc(N, 1); long base = N / 2, h = base + pos, L = strlen(t);
  for (long i = 0; i < L; i++) a[base + i] = (unsigned char)(t[i] - '0');
  long run = 0, primero = -1, veces = 0, lo = base, hi = base + L; /* cuenta de 1s seguidos: se recalcula localmente */
  for (long p = 0; p < max; p++) {
    /* 1111 alrededor de la cabeza (lo unico que cambia) */
    for (long k = h - 3; k <= h; k++) if (a[k] && a[k + 1] && a[k + 2] && a[k + 3]) { veces++; if (primero < 0) { primero = p; printf("1111 en el paso %ld, estado %c\n", p, 'A' + q); } break; }
    const char *g = T + 7 * q + 3 * a[h];
    if (*g == '-') { printf("PARA en el paso %ld (estado %c lee 1); pasos con 1111 cerca de la cabeza: %ld\n", p, 'A' + q, veces); return 0; }
    a[h] = (unsigned char)(*g - '0'); h += g[1] == 'R' ? 1 : -1; q = g[2] - 'A';
    if (h < 8 || h > N - 8) { puts("FUERA"); return 1; }
    (void)run; (void)lo; (void)hi;
  }
  printf("sin parar en %ld pasos; pasos con 1111 cerca de la cabeza: %ld (primero %ld)\n", max, veces, primero); return 0;
}
