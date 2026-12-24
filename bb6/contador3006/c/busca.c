/* busca.c — fase 2: ¿para alguna configuracion general de 3006?  Definicion en ESPECIFICACION.md.
 * uso: busca una "CINTA" ESTADO POS PASOS   corre una cinta de celdas (0/1) con la cabeza en POS
 *      busca reg "FICHAS" K                 imprime los K registros siguientes a una cinta en fichas
 *      busca todo BLOQUES VMAX PASOS        recorre todas las configuraciones generales
 *      busca azar SEMILLA N BLOQUES VMAX PASOS */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define N (1 << 22)
static unsigned char T[N];
static long lo, hi, pos; static int q;
static const char *TAB = "1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---";
static int W[12], S[12], D[12];
static void tabla(void) {
  for (int i = 0; i < 6; i++) for (int r = 0; r < 2; r++) {
    const char *g = TAB + 7 * i + 3 * r; int k = 2 * i + r;
    if (g[2] == '-') { S[k] = -1; continue; }
    W[k] = g[0] - '0'; D[k] = g[1] == 'R' ? 1 : -1; S[k] = g[2] - 'A';
  }
}
static void limpia(void) { memset(T + lo - 8, 0, (size_t)(hi - lo + 17)); lo = hi = N / 2; }
static void cel(int v) { T[hi++] = (unsigned char)v; }
static void ficha(int c, long n) {
  if (c == 'n') for (long i = 0; i < n; i++) { cel(1); cel(0); }
  else if (c == 'S') { cel(0); cel(1); cel(1); cel(0); cel(0); }
  else cel(c - '0');
}
static void cierra(void) { cel(1); pos = hi; q = 4; }
/* 1 = para; 0 = no para en max pasos; 2 = se acabo la cinta */
static int corre(long long max, long long *t) {
  for (long long i = 0; i < max; i++) {
    int k = 2 * q + T[pos];
    if (S[k] < 0) { *t = i + 1; return 1; }
    T[pos] = (unsigned char)W[k]; pos += D[k]; q = S[k];
    if (pos < lo) { lo = pos; if (pos < 16) return 2; }
    if (pos > hi) { hi = pos; if (pos > N - 16) return 2; }
  }
  *t = max; return 0;
}
static void imprime(const long *n, const char *s, int k) {
  for (int i = 0; i <= k; i++) { if (i) printf(" %c ", s[i]); printf("%ld", n[i]); }
}
static void pon(const long *n, const char *s, int k) {
  limpia();
  for (int i = 0; i <= k; i++) { if (i) ficha(s[i], 0); ficha('n', n[i]); }
  cierra();
}
static uint64_t x;
static uint64_t rnd(void) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return x; }
static long paran, probadas, sincinta;
static void prueba(const long *n, const char *s, int k, long long max) {
  long long t; pon(n, s, k); int r = corre(max, &t); probadas++;
  if (r == 2) sincinta++;
  if (r == 1) { paran++; printf("PARA %lld  ", t); imprime(n, s, k); printf("\n"); }
}
int main(int c, char **v) {
  tabla(); lo = hi = N / 2;
  if (c > 5 && !strcmp(v[1], "una")) {
    limpia(); for (const char *p = v[2]; *p; p++) cel(*p - '0');
    pos = lo + atol(v[4]); q = v[3][0] - 'A'; long long t; int r = corre(atoll(v[5]), &t);
    printf("%s %lld\n", r == 1 ? "HALT" : r == 0 ? "sigue" : "sin cinta", t); return 0;
  }
  if (c > 3 && !strcmp(v[1], "reg")) {
    limpia(); char *d = strdup(v[2]);
    for (char *p = strtok(d, " "); p; p = strtok(NULL, " "))
      if (*p == '<') ficha('n', atol(p + 1)); else ficha(*p, 0);
    cierra(); int K = atoi(v[3]); long long t = 0;
    while (K) {
      int k = 2 * q + T[pos]; if (S[k] < 0) { printf("HALT %lld\n", t + 1); return 0; }
      long h = hi; T[pos] = (unsigned char)W[k]; pos += D[k]; q = S[k]; t++;
      if (pos < lo) lo = pos;
      if (pos > h) { hi = pos; if (q == 4 && T[pos] == 0 && T[pos - 1] == 1) {
        K--; printf("%lld ", t); for (long i = lo; i <= pos - 2; i++) putchar('0' + T[i]); printf("\n"); } }
    }
    return 0;
  }
  long n[16]; char s[17];
  if (c > 4 && !strcmp(v[1], "todo")) {
    int B = atoi(v[2]); long V = atol(v[3]); long long max = atoll(v[4]);
    long tot = 1; for (int i = 0; i < B; i++) tot *= V + 1;
    for (int j = 1; j < B; j++) for (int d = 0; d < 2; d++) for (int m = 0; m < 1 << (j - 1); m++) {
      for (int i = 1; i < B; i++) s[i] = i > j ? 'S' : i == j ? '0' + d : (m >> (i - 1) & 1) ? '0' : 'S';
      for (long e = 0; e < tot; e++) { long y = e; for (int i = 0; i < B; i++) { n[i] = y % (V + 1); y /= V + 1; } prueba(n, s, B - 1, max); }
    }
  } else if (c > 6 && !strcmp(v[1], "azar")) {
    x = strtoull(v[2], 0, 10) * 0x9E3779B97F4A7C15ull | 1; long M = atol(v[3]); int B = atoi(v[4]); long V = atol(v[5]);
    for (long i = 0; i < M; i++) {
      int j = 1 + (int)(rnd() % (uint64_t)(B - 1));
      for (int a = 1; a < B; a++) s[a] = a > j ? 'S' : a == j ? (rnd() & 1 ? '1' : '0') : (rnd() & 1 ? '0' : 'S');
      for (int a = 0; a < B; a++) n[a] = (long)(rnd() % (uint64_t)(V + 1));
      prueba(n, s, B - 1, atoll(v[6]));
    }
  } else { fprintf(stderr, "uso: ver cabecera\n"); return 2; }
  printf("# probadas %ld, paran %ld, sin cinta %ld\n", probadas, paran, sincinta);
  return 0;
}
