/* macro.c — 3006 por registros E (fase 3).  Un registro cuesta O(1).
 * uso: macro ver N            imprime los N primeros registros (celdas), sin saltos
 *      macro fin N            como ver, con saltos, solo la cinta del registro N o el primero despues
 *      macro h1 SEMILLA N BMAX VMAX EVENTOS [ver]   arranques al azar (fase 5)
 *      macro g ...  igual que h1, con bloques 2 mod 4, separadores S y fase buena
 *      macro m2 ... igual que h1, con todos los bloques >= 2
 *      macro sube SEMILLA RONDAS B VMAX EVENTOS PACIENCIA   busqueda dirigida (fase 6)
 *      macro largo EVENTOS    corre con saltos y avisa si se congela un 1 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef long long ll;
typedef struct { ll v; int p, n, pd; char s; } Nodo;   /* s: separador a su izquierda, E = borde */
static Nodo *A; static int cap = 1 << 20, usados = 1, libre = 0, pri, ult, act; static ll reg, nmal;
static int nuevo(ll v, char s) {
  int i = libre;
  if (i) libre = A[i].n;
  else { if (usados == cap) { cap *= 2; A = realloc(A, sizeof(Nodo) * (size_t)cap); if (!A) { puts("MEMORIA"); exit(3); } } i = usados++; }
  A[i] = (Nodo){v, 0, 0, 0, s}; return i;
}
static void quita(int i) {
  if (A[i].p) A[A[i].p].n = A[i].n; else pri = A[i].n;
  if (A[i].n) A[A[i].n].p = A[i].p; else ult = A[i].p;
  A[i].n = libre; libre = i;
}
static void mete_antes(int i, int q) { /* i justo antes de q */
  A[i].n = q; A[i].p = A[q].p; if (A[q].p) A[A[q].p].n = i; else pri = i; A[q].p = i;
}
#include <setjmp.h>
static jmp_buf fuera; static int en_h1; static const char *falta;
static void para(const char *m) { if (en_h1) { falta = m; longjmp(fuera, 1); } printf("REGLA QUE FALTA: %s en registro %lld\n", m, reg); exit(4); }
static int fin2; /* 1: el registro intermedio "0 1 1" va antes del estado guardado */
static void extremo(void) {
  int z = ult;
  if (A[z].v >= 2) A[z].v -= 2;
  else if (A[z].v == 1) { int w = A[z].p; quita(z); A[w].v += 2; }
  else { if (act && A[act].s == '1') { nmal++; if (!en_h1 && nmal <= 20) printf("CONGELA 1 en registro %lld\n", reg); }
    A[z].s = '0'; A[z].v = 2; A[z].pd = act; act = z; reg++; fin2 = 1; }
}
static void paso(void) {
  fin2 = 0; reg++;
  int d = act, solo = d ? d == ult : pri == ult; ll Y;
  if (!d) {
    int i = nuevo(2, 'E'); A[pri].s = 'S'; mete_antes(i, pri); extremo(); return;
  }
  Y = solo ? A[d].v : A[d].v + 2;
  int P = A[d].p, Q = A[P].p; ll x = A[P].v; char s = A[P].s;
  if (A[d].s == '1') {
    if (x == 0 && s == '1') { A[Q].v += Y + 2; act = A[P].pd; quita(P); quita(d); }
    else { A[d].s = '0'; A[d].v = Y + 1; }
  } else if (x >= 2) { A[P].v = x - 2; A[d].s = '1'; A[d].v = Y + 3; }
  else if (x == 1) {
    if (s == 'S') { A[P].s = '0'; A[P].v = 0; A[P].pd = A[d].pd; A[d].pd = P; A[d].s = '1'; A[d].v = Y + 4; }
    else if (s == '0') { A[Q].v += Y + 3; act = A[P].pd; quita(P); quita(d); }
    else if (s == 'E') { A[P].v = Y + 3; act = 0; quita(d); }
    else { if (!A[Q].v) para("0 1 1 0"); A[Q].v--; A[P].v = 3; A[P].s = '0'; act = P; A[d].s = 'S'; A[d].v = Y - 2 + 2 * solo; if (solo) { extremo(); return; } }
  } else {
    if (s == 'S') {
      A[P].s = '0'; A[P].pd = A[d].pd;
      int u = nuevo(0, '1'), w = nuevo(2, '1'); mete_antes(u, d); mete_antes(w, d);
      A[u].pd = P; A[w].pd = u; act = w; A[d].s = 'S'; A[d].v = solo ? Y : Y - 2; if (solo) { extremo(); return; }
    } else if (s == '0') {
      if (!A[Q].v && A[Q].s != 'S' && A[Q].s != '0') para("1 0 0 0 0");
      A[d].s = 'S'; A[d].v = solo ? Y : Y - 2;
      if (A[Q].v) { A[Q].v--; A[P].s = '1'; A[P].v = 2; act = P; }
      else if (A[Q].s == 'S') { A[Q].s = '0'; A[Q].pd = A[P].pd; A[P].pd = Q; A[P].s = '1'; A[P].v = 3; act = P; }
      else if (A[Q].s == '0') { int c = A[Q].p; A[c].v += 2; act = A[Q].pd; quita(P); quita(Q); }
      if (solo) { extremo(); return; }
    } else para(s == '1' ? "1 0 0" : "borde 0 0");
  }
  if (act && !A[act].p) { int k = nuevo(0, 'E'); mete_antes(k, act); }
  /* borde: bloque 0 seguido de 0 es cinta en blanco */
  if (A[pri].v == 0 && A[pri].n && A[A[pri].n].s == '0') { int b = pri; if (act == A[b].n) act = 0; quita(b); A[pri].s = 'E'; }
  if (!solo) extremo();
}
static void inicia(int B, const ll *n, const char *s);
/* reserva: un registro en celdas reales, para los giros que pasan por encima de varios 1.
 * 0 = hecho, 1 = la maquina para, 2 = cinta demasiado larga */
#define CEL (1 << 20)
static int reserva(void) {
  static const char *TAB = "1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---";
  static unsigned char T[2 * CEL]; static ll n[CEL]; static char sp[CEL]; ll r0 = reg, tot = 0;
  for (int i = pri; i; i = A[i].n) tot += 2 * A[i].v + 5;
  if (tot > CEL - 100) return 2;
  memset(T, 0, sizeof T); int h = CEL / 2;
  for (int i = pri; i; i = A[i].n) {
    if (A[i].s == 'S') { T[h + 1] = T[h + 2] = 1; h += 5; } else if (A[i].s != 'E') T[h++] = (unsigned char)(A[i].s - '0');
    for (ll k = 0; k < A[i].v; k++) { T[h] = 1; h += 2; }
  }
  T[h++] = 1; int q = 4, hi = h;
  for (;;) {
    const char *g = TAB + 7 * q + 3 * T[h]; if (*g == '-') return 1;
    T[h] = (unsigned char)(*g - '0'); h += g[1] == 'R' ? 1 : -1; q = g[2] - 'A';
    if (h < 4 || h > 2 * CEL - 4) return 2;
    if (h > hi) { hi = h; if (q == 4 && !T[h] && T[h - 1]) break; }
  }
  int i = 0, B = 0, e = h - 1; while (i < e && !T[i]) i++;
  n[0] = 0;
  while (i < e) {
    if (i + 5 <= e && !T[i] && T[i + 1] && T[i + 2] && !T[i + 3] && !T[i + 4]) { sp[++B] = 'S'; n[B] = 0; i += 5; }
    else if (i + 2 <= e && T[i] && !T[i + 1]) { n[B]++; i += 2; }
    else { sp[++B] = (char)('0' + T[i]); n[B] = 0; i++; }
  }
  inicia(B + 1, n, sp); reg = r0; return 0; /* paso() ya conto este registro */
}
/* trios: tres separadores 1 seguidos con bloques vacios en medio (parte del patron de parada) */
static ll pares, trios;
static ll ctx[8][4][8]; /* bloque b, separador, bloque a, justo a la izquierda del trio */
static void mira(void) {
  int w = act; if (!w || A[w].s != '1') return;
  int P = A[w].p; if (A[P].v || A[P].s != '1') return;
  pares++; int Q = A[P].p; if (!Q || A[Q].v || A[Q].s != '1') return;
  trios++;
  int a = A[Q].p, b = A[a].p; ll va = A[a].v, vb = b ? A[b].v : 0;
#define CLS(x) ((x) < 4 ? (int)(x) : 4 + (int)((x) & 3))
  ctx[CLS(vb)][b ? (A[a].s == 'S' ? 0 : A[a].s - '0' + 1) : 3][CLS(va)]++;
}
static int salta(ll max) {
  int d = act; if (!d || A[d].s != '1') return 0;
  int P = A[d].p; ll k = A[P].v / 2; int solo = d == ult;
  if (!solo) { ll h = A[ult].v / 4; if (h < k) k = h; }
  if (max > 0 && 2 * k > max - reg) k = (max - reg) / 2;
  if (k <= 0) return 0;
  A[P].v -= 2 * k;
  if (solo) A[d].v += 4 * k; else { A[d].v += 8 * k; A[ult].v -= 4 * k; }
  reg += 2 * k; if (A[d].v > (1LL << 61)) { puts("DESBORDA"); exit(3); } return 1;
}
static void cinta(int coda) {
  for (int i = pri; i; i = A[i].n) {
    if (coda && i == ult) { printf("011"); break; }
    if (A[i].s == 'S') printf("01100"); else if (A[i].s != 'E') putchar(A[i].s);
    for (ll k = 0; k < A[i].v; k++) printf("10");
  }
  printf("\n");
}
static unsigned long long rx;
static unsigned long long rnd(void) { rx ^= rx << 13; rx ^= rx >> 7; rx ^= rx << 17; return rx; }
static void inicia(int B, const ll *n, const char *s) {
  usados = 1; libre = 0; reg = 0; act = 0; int a = 0;
  for (int i = 0; i < B; i++) {
    int k = nuevo(n[i], i ? s[i] : 'E'); A[k].p = a; if (a) A[a].n = k; else pri = k; a = k;
    if (i && s[i] != 'S') { A[k].pd = act; act = k; }
  }
  ult = a;
  while (A[pri].v == 0 && A[pri].n && A[A[pri].n].s == '0') { int b = pri; if (act == A[b].n) act = 0; quita(b); A[pri].s = 'E'; }
}
/* h1 SEMILLA N BMAX VMAX EVENTOS [ver]: arranques generales al azar */
static int claseG; static ll minimo; /* minimo de cada bloque (clase m) */
static void h1(char **v, int ver) {
  rx = strtoull(v[2], 0, 10) * 0x9E3779B97F4A7C15ull | 1; long N = atol(v[3]); int BM = atoi(v[4]); ll V = atoll(v[5]), E = atoll(v[6]);
  volatile long malos = 0, largos = 0; en_h1 = 1;
  for (volatile long i = 0; i < N; i++) {
    ll n[32]; char s[32]; int B = 2 + (int)(rnd() % (unsigned)(BM - 1)), j = 1 + (int)(rnd() % (unsigned)(B - 1));
    for (int a = 0; a < B; a++) { n[a] = minimo + (ll)(rnd() % (unsigned long long)(V + 1 - minimo)); s[a] = a > j ? 'S' : a == j ? (rnd() & 1 ? '1' : '0') : (rnd() & 1 ? '0' : 'S'); }
    if (claseG) { /* solo S, bloques 2 mod 4, fase buena */
      for (int a = 0; a < B; a++) { n[a] = 4 * (n[a] / 4) + 2; if (a != j) s[a] = 'S'; }
      if (s[j] == '1') { if (j < B - 1) n[B - 1] += 2; else n[B - 1] += 3; }
    }
    inicia(B, n, s);
    if (ver) { for (int a = 0; a < B; a++) printf("%s%c%s<%lld>", a ? " " : "", a ? s[a] : ' ', a ? " " : "", n[a]); printf("\n"); }
    volatile ll e = 0; int r = 0;
    if (setjmp(fuera)) {
      r = reserva(); e++;
      if (r) {
        if (r == 1) malos++; else largos++;
        if (r == 1) { printf("PARA reg %lld |", reg); for (int a = 0; a < B; a++) { if (a) printf(" %c ", s[a]); else printf(" "); printf("<%lld>", n[a]); } printf("\n"); fflush(stdout); }
        continue;
      }
      if (ver) cinta(0);
    }
    for (; e < E; e++) if (ver) { paso(); if (fin2) cinta(1); cinta(0); } else if (!salta(0)) { paso(); mira(); }
    if (ver) printf("--\n");
  }
  printf("# arranques %ld, paran %ld, cinta larga %ld\n", N, malos, largos);
  printf("# congela1 %lld, pares 1<0>1 activos %lld, trios %lld\n", nmal, pares, trios);
  const char *cl[] = {"0", "1", "2", "3", "4+4k", "5+4k", "6+4k", "7+4k"}, *se[] = {"S", "0", "1", "borde"};
  for (int i = 0; i < 8; i++) for (int j = 0; j < 4; j++) for (int k = 0; k < 8; k++)
    if (ctx[i][j][k]) printf("ctx %8lld  <%s> %s <%s> 1<0>1<0>1\n", ctx[i][j][k], cl[i], se[j], cl[k]);
}
/* nota del estado: cuan cerca esta de <1> 0 1 1 1 congelado */
static int nota(void) {
  int m = 0;
  for (int w = act; w; w = A[w].pd) {
    int k = 0, i = w; while (i && A[i].s == '1' && A[i].p && !A[A[i].p].v) { k++; i = A[i].p; }
    if (k && i && A[i].s == '0' && A[i].p && A[A[i].p].v == 1) { int t = 2 * k - (w == act); if (t > m) m = t; }
  }
  return m;
}
/* sube SEMILLA RONDAS B VMAX EVENTOS PACIENCIA */
static ll dist; /* con nota 5: menor z visto en ese registro (0 = coincidencia) */
static int corrida(int B, const ll *n, const char *s, ll E, int *para1) {
  volatile ll e = 0; volatile int m = 0; *para1 = 0; dist = 1LL << 60; inicia(B, n, s);
  if (setjmp(fuera)) { int r = reserva(); e++; if (r) { *para1 = r == 1; return m + (r == 1 ? 100 : 0); } }
  for (; e < E; e++) if (!salta(0)) { paso(); int t = nota(); if (t > m) m = t; if (t == 5) { ll z = act == ult ? 1LL << 40 : A[ult].v; if (z < dist) dist = z; } }
  return m;
}
static void sube(char **v) {
  rx = strtoull(v[2], 0, 10) * 0x9E3779B97F4A7C15ull | 1; long R = atol(v[3]); int B = atoi(v[4]); ll V = atoll(v[5]), E = atoll(v[6]); long pac = atol(v[7]);
  long hist[128] = {0}; en_h1 = 1; int hall = 0, p1;
  for (long r = 0; r < R; r++) {
    ll n[32], q[32]; char s[33]; int j = 2 + (int)(rnd() % (unsigned)(B - 3));
    for (int a = 0; a < B; a++) { n[a] = 2 + (ll)(rnd() % (unsigned long long)(V - 1)); s[a] = a == j ? '1' : 'S'; }
    if (getenv("INI")) { /* arranque dado: "j n0 n1 ..." con el defecto 1 antes del bloque j */
      char *d = strdup(getenv("INI")), *p = strtok(d, " "); j = atoi(p);
      for (int a = 0; a < B; a++) { n[a] = atoll(strtok(NULL, " ")); s[a] = a == j ? '1' : 'S'; } free(d);
    }
    int m = corrida(B, n, s, E, &p1); ll dm = dist;
    for (long t = 0; t < pac && m < 100; t++) {
      memcpy(q, n, sizeof n); int k = 1 + (int)(rnd() % 3);
      while (k--) q[rnd() % (unsigned)B] = 2 + (ll)(rnd() % (unsigned long long)(V - 1));
      int u = corrida(B, q, s, E, &p1); ll du = dist; if (u > m || (u == m && du < dm)) t = 0;
      if (u > m || (u == m && (du <= dm || rnd() % 50 == 0))) { m = u; dm = du; memcpy(n, q, sizeof n); }
    }
    hist[m > 100 ? 100 : m]++;
    if (m >= 100 || m >= 5) { printf("%s nota %d reg %lld z %lld |", m >= 100 ? "PARA" : "cerca", m, reg, dm); for (int a = 0; a < B; a++) { if (a) printf(" %c ", s[a]); else printf(" "); printf("<%lld>", n[a]); } printf("\n"); fflush(stdout); if (m >= 100 && ++hall >= 5) break; }
  }
  printf("# notas:"); for (int i = 0; i < 128; i++) if (hist[i]) printf(" %d:%ld", i, hist[i]); printf("\n");
}
int main(int c, char **v) {
  if (c < 3) return 2;
  ll M = atoll(v[2]); A = malloc(sizeof(Nodo) * (size_t)cap); setvbuf(stdout, 0, _IOFBF, 1 << 16);
  if (c > 6 && !strcmp(v[1], "g")) { claseG = 1; h1(v, c > 7); return 0; }
  if (c > 7 && !strcmp(v[1], "sube")) { sube(v); return 0; }
  if (c > 6 && !strcmp(v[1], "m2")) { minimo = 2; h1(v, c > 7); return 0; }
  if (c > 6 && !strcmp(v[1], "h1")) { h1(v, c > 7); return 0; }
  /* registro del paso 431: <2> S <2> S <2> S <0> 1 <5>  (reach431, del otro equipo) */
  ll n0[] = {2, 2, 2, 0, 5}; const char *s0 = "ESSS1"; int a = 0;
  for (int i = 0; i < 5; i++) { int k = nuevo(n0[i], s0[i]); A[k].p = a; if (a) A[a].n = k; else pri = k; a = k; }
  ult = act = a;
  if (!strcmp(v[1], "ver")) { cinta(0); while (reg < M) { paso(); if (fin2) cinta(1); cinta(0); } }
  else if (!strcmp(v[1], "fin")) { while (reg < M) if (!salta(M)) paso(); printf("%lld ", reg); cinta(0); }
  else {
    ll e = 0, sig = 1; int bl = 0;
    for (; e < M; e++) { if (!salta(0)) paso(); if (e == sig) { printf("evento %lld registro %lld nodos %d z %lld\n", e, reg, usados, A[ult].v); fflush(stdout); sig *= 4; } }
    for (int i = pri; i; i = A[i].n) bl++;
    printf("FIN eventos %lld registro %lld bloques %d congela1 %lld\n", e, reg, bl, nmal);
  }
  return 0;
}
