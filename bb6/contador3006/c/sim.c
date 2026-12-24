/* sim.c — simulador propio (MAR, TecNM) de una maquina de 6 estados y 2 simbolos.
 * Imprime cada "registro E": la cabeza en una celda nueva por la derecha, en estado E, leyendo 0,
 * con un 1 a su izquierda.  Formato:  PASOS OFFSET CINTA
 *   OFFSET = posicion de la celda mas a la izquierda visitada, respecto a la celda inicial (<= 0)
 *   CINTA  = celdas desde esa celda hasta dos antes de la cabeza, leidas de izquierda a derecha con
 *            S = 01100 y <n> = (10)^n (lectura voraz: primero S, luego 10, luego la celda sola),
 *            seguidas de "1[E]0".
 * Con -e imprime el formato de erec.c del otro equipo (sin OFFSET) para compararlo byte a byte.
 * uso: sim MAQUINA PASOS_MAX [-e]
 * Implementacion independiente de erec.c: cinta en dos pilas (izquierda y derecha de la cabeza). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { unsigned char *c; long n, cap; } Pila;

static void push(Pila *p, unsigned char v) {
  if (p->n == p->cap) {
    p->cap = p->cap ? 2 * p->cap : 1 << 20;
    p->c = realloc(p->c, (size_t)p->cap);
    if (!p->c) { perror("realloc"); exit(2); }
  }
  p->c[p->n++] = v;
}
static unsigned char pop(Pila *p) { return p->n ? p->c[--p->n] : 0; }

/* Escribe la cinta de izquierda a derecha: celdas a[0..n-1]. */
static void escribe(const unsigned char *a, long n) {
  long i = 0, corrida = 0;
  while (i < n) {
    if (i + 5 <= n && a[i] == 0 && a[i + 1] == 1 && a[i + 2] == 1 && a[i + 3] == 0 && a[i + 4] == 0) {
      if (corrida) { printf("<%ld>", corrida); corrida = 0; }
      putchar('S'); i += 5; continue;
    }
    if (i + 2 <= n && a[i] == 1 && a[i + 1] == 0) { corrida++; i += 2; continue; }
    if (corrida) { printf("<%ld>", corrida); corrida = 0; }
    putchar(a[i] ? '1' : '0'); i++;
  }
  if (corrida) printf("<%ld>", corrida);
  printf("1[E]0\n");
}

int main(int argc, char **argv) {
  if (argc < 3 || strlen(argv[1]) != 41) { fprintf(stderr, "uso: sim MAQUINA PASOS_MAX [-e]\n"); return 2; }
  int modo_e = argc > 3 && !strcmp(argv[3], "-e");
  int esc[6][2], mov[6][2], sig[6][2];
  for (int q = 0; q < 6; q++)
    for (int r = 0; r < 2; r++) {
      const char *t = argv[1] + 7 * q + 3 * r;
      if (t[2] == '-') { sig[q][r] = -1; esc[q][r] = mov[q][r] = 0; continue; }
      esc[q][r] = t[0] - '0'; mov[q][r] = (t[1] == 'R') ? 1 : -1; sig[q][r] = t[2] - 'A';
    }
  long long max = atoll(argv[2]);
  Pila izq = {0}, der = {0};
  unsigned char cab = 0;
  int q = 0;
  long pos = 0, minpos = 0, maxpos = 0;
  unsigned char *buf = NULL;
  long bcap = 0;
  long long t = 0;
  while (t < max) {
    int r = cab, s = sig[q][r];
    if (s < 0) { printf("HALT %lld\n", t + 1); return 0; }
    unsigned char w = (unsigned char)esc[q][r];
    if (mov[q][r] > 0) { push(&izq, w); cab = pop(&der); pos++; }
    else { push(&der, w); cab = pop(&izq); pos--; }
    q = s; t++;
    if (pos < minpos) minpos = pos;
    if (pos > maxpos) {
      maxpos = pos;
      if (q == 4 && cab == 0 && izq.n > 0 && izq.c[izq.n - 1] == 1) {
        /* celdas desde minpos hasta pos-2: son izq.c[ k ] para las de mas a la izquierda;
           izq tiene pos-minpos celdas (puede tener ceros de mas si la pila guarda relleno: no lo guarda). */
        long n = pos - minpos;        /* celdas minpos..pos-1 */
        if (izq.n != n) { fprintf(stderr, "pila izquierda inesperada: %ld vs %ld\n", izq.n, n); return 3; }
        if (n - 1 > bcap) { bcap = 2 * n; buf = realloc(buf, (size_t)bcap); if (!buf) { perror("realloc"); return 2; } }
        memcpy(buf, izq.c, (size_t)(n - 1)); /* minpos..pos-2 */
        if (modo_e) printf("%lld ", t); else printf("%lld %ld ", t, minpos);
        escribe(buf, n - 1);
      }
    }
  }
  printf("END %lld\n", t);
  return 0;
}
