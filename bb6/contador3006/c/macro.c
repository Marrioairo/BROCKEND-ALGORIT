/* macro.c — 3006 por registros E (fase 3).  Un registro cuesta O(1).
 * uso: macro ver N            imprime los N primeros registros (celdas), sin saltos
 *      macro fin N            como ver, con saltos, solo la cinta del registro N o el primero despues
 *      macro h1 SEMILLA N BMAX VMAX EVENTOS [ver]   arranques al azar (fase 5)
 *      macro g ...  igual que h1, con bloques 2 mod 4, separadores S y fase buena
 *      macro m2 ... igual que h1, con todos los bloques >= 2
 *      macro sube SEMILLA RONDAS B VMAX EVENTOS PACIENCIA   busqueda dirigida (fase 6)
 *      macro barre "CINTA" I DESDE HASTA EVENTOS [PASO]   barrido de un bloque (fase 8)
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
static void fichas(void);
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
/* lee una cinta en fichas: "<5> S <12> S <5> 1 <9> ..." */
static int lee(const char *t, ll *n, char *s) {
  int B = 0; char *d = strdup(t);
  for (char *p = strtok(d, " "); p; p = strtok(NULL, " ")) {
    if (*p == '<') { n[B] = atoll(p + 1); if (!B) s[0] = 'E'; B++; }
    else s[B] = *p;
  }
  free(d); return B;
}
/* patrones A = <1> S y B = <1> 0 <0> 1 cerca de un nodo */
static ll cA, cB, primA = -1, primB = -1;
static int pmodo; /* 0: A = <1> S;  1: U = <1> seguido de un separador congelado (S, 0 o 1) */
static int patA(int i) {
  if (!pmodo) return i && A[i].v == 1 && A[i].n && A[A[i].n].s == 'S';
  int j = i ? A[i].n : 0; return j && A[i].v == 1 && j != act && A[j].s != 'E';
}
static ll cuentaU(void) { ll c = 0; for (int i = pri; i; i = A[i].n) c += patA(i); return c; }
static int patB(int i) { int j = i ? A[i].n : 0, k = j ? A[j].n : 0; return i && A[i].v == 1 && j && A[j].s == '0' && !A[j].v && k && A[k].s == '1'; }
static ll hB[2][4][3][2]; /* B: el 1 activo?, clase del bloque siguiente (0,1,par>=2,impar>=3), separador siguiente (S,0,1|fin), 1 activo despues? */
static void cuentaB(int i) {
  int j = A[i].n, k = A[j].n, b = A[k].v == 0 ? 0 : A[k].v == 1 ? 1 : A[k].v % 2 == 0 ? 2 : 3;
  int nx = A[k].n; int sp = !nx ? 2 : A[nx].s == 'S' ? 0 : A[nx].s == '0' ? 1 : 2;
  hB[k == act][b][sp][nx && nx == act]++;
}
static void mira_ab(int c0) {
  int vis[32], nv = 0;
  for (int r = 0; r < 2; r++) { int c = r ? act : c0; if (!c) c = pri; int i = c;
    for (int k = 0; k < 4 && A[i].p; k++) i = A[i].p;
    for (int k = 0; k < 8 && i; k++, i = A[i].n) vis[nv++] = i; }
  for (int i = ult, k = 0; i && k < 3; k++, i = A[i].p) vis[nv++] = i;
  int a = 0, b = 0; for (int k = 0; k < nv; k++) { a |= patA(vis[k]); if (patB(vis[k])) { if (!b) cuentaB(vis[k]); b = 1; } }
  if (a) { cA++; if (primA < 0) primA = reg; } if (b) { cB++; if (primB < 0) primB = reg; }
}
/* abazar SEMILLA N BMAX VMAX EVENTOS MIN: arranques al azar con bloques >= MIN; cuenta los que llegan a A y a B */
static void abazar(char **v) {
  rx = strtoull(v[2], 0, 10) * 0x9E3779B97F4A7C15ull | 1; long N = atol(v[3]); int BM = atoi(v[4]); ll V = atoll(v[5]), E = atoll(v[6]), MIN = atoll(v[7]);
  volatile long conA = 0, conB = 0, res = 0; volatile int imp = 0; en_h1 = 1;
  for (volatile long i = 0; i < N; i++) {
    ll n[32]; char s[32]; int B = 2 + (int)(rnd() % (unsigned)(BM - 1)), j = 1 + (int)(rnd() % (unsigned)(B - 1));
    for (int a = 0; a < B; a++) { n[a] = MIN + (ll)(rnd() % (unsigned long long)(V + 1 - MIN)); s[a] = a > j ? 'S' : a == j ? (rnd() & 1 ? '1' : '0') : (rnd() & 1 ? '0' : 'S'); }
    inicia(B, n, s); cA = cB = 0; primA = primB = -1;
    if (setjmp(fuera)) { res++; }
    else { mira_ab(act); for (ll e = 0; e < E && !cA; e++) { int c0 = act; if (!salta(0)) paso(); mira_ab(c0); } }
    if (cA) { conA++; if (imp < 12) { imp++; printf("A reg %lld |", primA); for (int a = 0; a < B; a++) { if (a) printf(" %c ", s[a]); else printf(" "); printf("<%lld>", n[a]); } printf("\n"); } }
    if (cB) conB++;
  }
  printf("# arranques %ld, con A %ld, con B %ld, reserva %ld\n", N, conA, conB, res);
}
/* hayA: busca <1> S en toda la cinta */
static int hayA(void) { for (int i = pri; i; i = A[i].n) if (patA(i)) return 1; return 0; }
/* sin1s SEMILLA N BMAX VMAX EVENTOS PERMITE [PREFIJO]: arranques generales sin <1> S (PERMITE=1: con A, control) */
static void sin1s(char **v) {
  rx = strtoull(v[2], 0, 10) * 0x9E3779B97F4A7C15ull | 1; long N = atol(v[3]); int BM = atoi(v[4]); ll V = atoll(v[5]), E = atoll(v[6]); int perm = atoi(v[7]), pre = v[8] ? atoi(v[8]) : 0;
  volatile long creaA = 0, par = 0, parSinA = 0, prob = 0, largos = 0; en_h1 = 1;
  for (volatile long i = 0; i < N; i++) {
    ll n[64]; char s[64]; int B = 2 + (int)(rnd() % (unsigned)(BM - 1)), j = 1 + (int)(rnd() % (unsigned)(B - 1));
    for (int a = 0; a < B; a++) { n[a] = (ll)(rnd() % (unsigned long long)(V + 1)); s[a] = a > j ? 'S' : a == j ? (rnd() & 1 ? '1' : '0') : (rnd() & 1 ? '0' : 'S'); }
    if (pre > 0) { /* prefijo (<2> S)^pre: el borde de la corrida real */
      memmove(n + pre, n, sizeof(ll) * (size_t)B); memmove(s + pre, s, (size_t)B); s[pre] = 'S';
      for (int a = 0; a < pre; a++) { n[a] = 2; s[a] = a ? 'S' : 'E'; } B += pre;
    }
    int tieneA = 0; for (int a = 0; a + 1 < B; a++) if (n[a] == 1 && s[a + 1] == 'S') tieneA = 1;
    if (tieneA != perm) { i--; continue; }
    prob++; inicia(B, n, s);
    if (!perm && hayA()) { printf("INICIO CON A?\n"); continue; }
    volatile int vioA = 0; volatile ll e = 0;
    if (setjmp(fuera)) {
      int r = reserva(); e++;
      if (r == 1) { par++; if (!vioA) { parSinA++; printf("PARA SIN A reg %lld |", reg); for (int a = 0; a < B; a++) { if (a) printf(" %c ", s[a]); else printf(" "); printf("<%lld>", n[a]); } printf("\n"); } continue; }
      if (r == 2) { largos++; continue; }
      if (!perm && !vioA && hayA()) goto creada;
    }
    for (; e < E; e++) {
      if (e < 60) paso(); else if (!salta(0)) paso();
      if (!perm && !vioA && (e < 60 ? hayA() : (mira_ab(act), cA))) {
      creada:
        vioA = 1; creaA++;
        if (creaA <= 15) { printf("CREA A reg %lld |", reg); for (int a = 0; a < B; a++) { if (a) printf(" %c ", s[a]); else printf(" "); printf("<%lld>", n[a]); } printf("\n"); }
      }
    }
    cA = 0;
  }
  { const char *bc[] = {"<0>", "<1>", "<par>", "<impar>"}, *sc[] = {"S", "0", "1/fin"};
    for (int a = 0; a < 2; a++) for (int b = 0; b < 4; b++) for (int c = 0; c < 3; c++) for (int d = 0; d < 2; d++) if (hB[a][b][c][d])
      printf("B %10lld  <1> 0 <0> %s %s %s%s\n", hB[a][b][c][d], a ? "[1]" : "1", bc[b], d ? "[" : "", sc[c]); }
  printf("# arranques %ld (con A al principio: %d), crean A %ld, paran %ld, paran sin A %ld, cinta larga %ld\n", prob, perm, creaA, par, parSinA, largos);
}
/* peligro real: <1> 0 <x> [d] y bloques 1 cerca del activo */
static void peligro(char **v) {
  ll E = atoll(v[2]); ll n0[] = {2, 2, 2, 0, 5}; inicia(5, n0, "ESSS1"); en_h1 = 1; ll cuenta = 0, unos = 0, ult1 = -1;
  if (setjmp(fuera)) { printf("RESERVA reg %lld\n", reg); return; }
  for (ll e = 0; e < E; e++) {
    if (!salta(0)) paso();
    int d = act; if (!d) continue;
    int P = A[d].p; if (!P) continue; int Q = A[P].p;
    if (Q && A[P].s == '0' && A[Q].v == 1) { cuenta++; if (cuenta <= 30 || cuenta % 1000 == 0) printf("PELIGRO reg %lld x %lld d %c z %lld\n", reg, A[P].v, A[d].s, A[ult].v); }
    int i = d; for (int k = 0; k < 4 && A[i].p; k++) i = A[i].p;
    for (int k = 0; k < 7 && i; k++, i = A[i].n) if (A[i].v == 1) { unos++; ult1 = reg; break; }
  }
  printf("# registros %lld, peligro %lld, registros con <1> cerca del activo %lld (ultimo %lld)\n", reg, cuenta, unos, ult1);
}
/* defectos real EVENTOS: cuantos defectos hay y donde salen bloques < 2 */
static void defectos(char **v) {
  ll n0[] = {2, 2, 2, 0, 5}; inicia(5, n0, "ESSS1"); en_h1 = 1; ll E = atoll(v[2]);
  ll hd[12] = {0}, xs[2][3] = {{0}}, ys[2] = {0}; ll umax = 0, ultd3 = -1;
  if (setjmp(fuera)) { printf("RESERVA reg %lld\n", reg); return; }
  for (ll e = 0; e < E; e++) {
    if (!salta(0)) paso();
    int k = 0; for (int d = act; d && k < 11; d = A[d].pd) k++;
    hd[k]++; if (k > umax) umax = k; if (k >= 3) ultd3 = reg;
    if (act) { int P = A[act].p; if (P && A[P].v < 2) xs[A[P].v][A[P].s == 'S' ? 0 : A[P].s == 'E' ? 2 : 1]++;
      int y = A[act].n ? act : 0; (void)y; if (A[act].v < 2 && act != ult) ys[A[act].v]++; }
  }
  printf("# registros %lld; defectos (0..10+):", reg); for (int i = 0; i < 12; i++) printf(" %lld", hd[i]);
  printf("\n  maximo %lld, ultimo registro con 3 o mas %lld\n", umax, ultd3);
  printf("  bloque x < 2 justo antes del activo: x=0 (S %lld, 0/1 %lld, borde %lld), x=1 (S %lld, 0/1 %lld, borde %lld)\n", xs[0][0], xs[0][1], xs[0][2], xs[1][0], xs[1][1], xs[1][2]);
  printf("  primer bloque de la zona < 2 (zona de 2+ bloques): y=0 %lld, y=1 %lld\n", ys[0], ys[1]);
}
/* etapa: mira una configuracion sin defectos; devuelve 1 si sale de K */
static ll eNoS, eCero, eUno, eTot;
/* rles: como rle, en un bufer */
static void rles(char *q, int cap) { char *f = q + cap - 64; *q = 0; for (int i = pri; i && q < f;) { int j = i, k = 0; while (j && A[j].v == A[i].v) { j = A[j].n; k++; } q += sprintf(q, k > 1 ? " <%lld>^%d" : " <%lld>", A[i].v, k); i = j; } }
/* rle: la cinta con repeticiones comprimidas, <v>^k */
static void rle(void) { for (int i = pri; i;) { int j = i, k = 0; while (j && A[j].v == A[i].v && (j == i || A[j].s == A[i].s || A[i].s == 'E')) { j = A[j].n; k++; } if (A[i].s != 'E') printf(" %c", A[i].s); printf(" <%lld>", A[i].v); if (k > 1) printf("^%d", k); i = j; } printf("\n"); }

static int etapa(void) {
  int malo = 0; eTot++;
  for (int i = pri; i; i = A[i].n) {
    if (A[i].s != 'S' && A[i].s != 'E') { eNoS++; malo = 1; }
    if (i != ult) { if (A[i].v == 0) { eCero++; malo = 1; } else if (A[i].v == 1) { eUno++; malo = 1; } }
  }
  return malo;
}
/* leer: como lee, con repeticiones <v>^k y separador S implicito entre repeticiones */
static int leer(const char *t, ll *n, char *s, int cap) {
  int B = 0; char *d = strdup(t);
  for (char *p = strtok(d, " "); p; p = strtok(NULL, " ")) {
    if (*p == '<') { ll v = atoll(p + 1); char *c = strchr(p, '^'); int k = c ? atoi(c + 1) : 1;
      for (int r = 0; r < k && B < cap; r++) { if (r) s[B] = 'S'; else if (!B) s[B] = 'E'; n[B++] = v; } }
    else s[B] = *p;
  }
  free(d); return B;
}
/* barrido "CINTA" EVENTOS: corre hasta la primera etapa que sigue a un barrido y la imprime */
static void barrido(char **v) {
  static ll n[1 << 16]; static char s[1 << 16]; int B = leer(v[2], n, s, 1 << 16); ll E = atoll(v[3]); en_h1 = 1;
  inicia(B, n, s); int era = 1;
  if (setjmp(fuera)) { int r = reserva(); if (r == 1) { printf("PARA reg %lld\n", reg); return; } if (r == 2) { printf("LARGA\n"); return; } }
  for (ll e = 0; e < E; e++) { if (!salta(0)) paso(); if (!act && !era) { eTot = 0; int m = etapa(); printf("%s reg %lld:", m ? "MALA" : "etapa", reg); rle(); return; } era = !act; }
  printf("SIN ETAPA reg %lld\n", reg);
}
/* etapas real EVENTOS | etapas azar SEMILLA N BMAX VMAX EVENTOS */
static void etapas(char **v) {
  en_h1 = 1;
  if (!strcmp(v[2], "real")) {
    ll n0[] = {2, 2, 2, 0, 5}; inicia(5, n0, "ESSS1"); ll E = atoll(v[3]), malos = 0;
    if (setjmp(fuera)) { printf("RESERVA reg %lld\n", reg); return; }
    ll sig = 1, borde = 0;
    for (ll e = 0; e < E; e++) { if (!salta(0)) paso(); if (!act) { eTot++;
        int k = 0; for (int i = pri; i && k < 12; i = A[i].n, k++) if (i != ult && A[i].v < 2) { borde++; if (borde < 10) { printf("BORDE reg %lld:", reg); rle(); } break; }
        if (eTot == sig) { sig *= 2; printf("etapa %lld reg %lld:", eTot, reg); if (etapa()) malos++; eTot--; rle(); } } }
    printf("# registros %lld, etapas %lld, muestras fuera de K %lld (no S %lld, bloques 0 %lld, bloques 1 %lld), borde con bloque < 2: %lld\n", reg, eTot, malos, eNoS, eCero, eUno, borde);
    return;
  }
  rx = strtoull(v[3], 0, 10) * 0x9E3779B97F4A7C15ull | 1; long N = atol(v[4]); int BM = atoi(v[5]); ll V = atoll(v[6]), E = atoll(v[7]);
  volatile long par = 0, fuera_ = 0, res = 0, sinvolver = 0, vuelve = 0;
  for (volatile long t = 0; t < N; t++) {
    ll n[64]; char s[64]; int B = 2 + (int)(rnd() % (unsigned)(BM - 1));
    for (int a = 0; a < B; a++) { n[a] = 2 + (ll)(rnd() % (unsigned long long)(V - 1)); s[a] = a ? 'S' : 'E'; }
    n[B - 1] = (ll)(rnd() % (unsigned long long)(V + 1));
    inicia(B, n, s); volatile int malo = 0, vol = 0;
    if (setjmp(fuera)) { int r = reserva(); if (r == 1) { par++; printf("PARA desde K:"); for (int a = 0; a < B; a++) printf(" <%lld>", n[a]); printf("\n"); continue; } if (r == 2) { res++; continue; } }
    static char prev[1 << 16], ante[1 << 16]; prev[0] = ante[0] = 0; int eraetapa = 1;
    for (ll e = 0; e < E && !malo; e++) { if (!salta(0)) paso();
      if (!act) { vol++;
        if (etapa()) { malo = 1; fuera_++; if (fuera_ < 25) { printf("FUERA desde"); for (int a = 0; a < B; a++) printf(" <%lld>", n[a]); printf(" en reg %lld\n   etapa tras el barrido anterior:%s\n   ultima etapa antes del barrido:%s\n   ahora:", reg, ante, prev); rle(); } }
        else { rles(prev, 1 << 16); if (!eraetapa) strcpy(ante, prev); }
      }
      eraetapa = !act; }
    if (vol) vuelve++; else sinvolver++;
  }
  printf("# arranques %ld, paran %ld, salen de K %ld, vuelven a etapa %ld, sin volver %ld, cinta larga %ld\n", N, par, fuera_, vuelve, sinvolver, res);
}
/* ventchk SEMILLA N REG: control de la ventana; toda creacion global del patron tiene que verse en la ventana */
static void ventchk(char **v) {
  rx = strtoull(v[2], 0, 10) * 0x9E3779B97F4A7C15ull | 1; long N = atol(v[3]); ll R = atoll(v[4]);
  volatile long crea = 0, fallo = 0; en_h1 = 1;
  for (volatile long t = 0; t < N; t++) {
    ll n[64]; char s[64]; int B = 2 + (int)(rnd() % 9u), j = 1 + (int)(rnd() % (unsigned)(B - 1));
    for (int a = 0; a < B; a++) { n[a] = (ll)(rnd() % 9u); s[a] = a > j ? 'S' : a == j ? (rnd() & 1 ? '1' : '0') : (rnd() & 1 ? '0' : 'S'); }
    memmove(n + 4, n, sizeof(ll) * (size_t)B); memmove(s + 4, s, (size_t)B); s[4] = 'S';
    for (int a = 0; a < 4; a++) { n[a] = 2; s[a] = a ? 'S' : 'E'; } B += 4;
    inicia(B, n, s); if (setjmp(fuera)) continue;
    for (ll e = 0; e < R; e++) {
      ll c0 = cuentaU(); int a0 = act; if (!salta(0)) paso(); ll c1 = cuentaU();
      cA = 0; mira_ab(a0);
      if (c1 > c0) { crea++; if (!cA) { fallo++; if (fallo < 5) { printf("FALLO reg %lld:", reg); fichas(); } } }
    }
  }
  printf("# arranques %ld, creaciones %ld, fuera de la ventana %ld\n", N, crea, fallo);
}
/* fichas: la cinta en fichas, el defecto activo entre corchetes */
static void fichas(void) {
  for (int i = pri; i; i = A[i].n) {
    if (A[i].s != 'E') { if (i == act) printf(" [%c]", A[i].s); else printf(" %c", A[i].s); }
    printf(" <%lld>", A[i].v);
  }
  printf("\n");
}
/* traza "CINTA" EVENTOS: los registros en fichas cuando cambia algo que no es la zona */
static void traza(char **v) {
  ll n[64]; char s[65]; int B = lee(v[2], n, s); ll E = atoll(v[3]); en_h1 = 1;
  inicia(B, n, s);
  if (setjmp(fuera)) { int r = reserva(); printf("RESERVA %d reg %lld\n", r, reg); if (r) return; }
  int ua = -1, na = -1;
  for (ll e = 0; e < E; e++) {
    paso(); int nb = 0; for (int i = pri; i; i = A[i].n) nb++;
    if (getenv("TODO") || act != ua || nb != na || fin2) { printf("%lld z=%lld:", reg, A[ult].v); fichas(); ua = act; na = nb; }
  }
}
/* barre "CINTA" I DESDE HASTA EVENTOS [PASO]: el bloque I recorre el intervalo */
static void barre(char **v, int c) {
  ll n[64]; char s[65]; int B = lee(v[2], n, s), I = atoi(v[3]); ll a = atoll(v[4]), b = atoll(v[5]), E = atoll(v[6]);
  ll paso = c > 7 ? atoll(v[7]) : 1; long hist[128] = {0}, par = 0; en_h1 = 1; int p1;
  if (I < 0) I += B;
  for (ll x = a; x <= b; x += paso) {
    n[I] = x; int m = corrida(B, n, s, E, &p1);
    hist[m > 100 ? 100 : m]++;
    if (p1) { par++; printf("PARA reg %lld |", reg); for (int k = 0; k < B; k++) { if (k) printf(" %c ", s[k]); else printf(" "); printf("<%lld>", n[k]); } printf("\n"); fflush(stdout); }
  }
  printf("# valores %lld, paran %ld, notas:", (b - a) / paso + 1, par); for (int i = 0; i < 128; i++) if (hist[i]) printf(" %d:%ld", i, hist[i]); printf("\n");
}
int main(int c, char **v) {
  if (c < 3) return 2;
  ll M = atoll(v[2]); A = malloc(sizeof(Nodo) * (size_t)cap); setvbuf(stdout, 0, _IOFBF, 1 << 16);
  if (c > 6 && !strcmp(v[1], "g")) { claseG = 1; h1(v, c > 7); return 0; }
  if (getenv("PAT")) pmodo = atoi(getenv("PAT"));
  if (c > 2 && !strcmp(v[1], "defectos")) { defectos(v); return 0; }
  if (c > 3 && !strcmp(v[1], "barrido")) { barrido(v); return 0; }
  if (c > 2 && !strcmp(v[1], "etapas")) { etapas(v); return 0; }
  if (c > 4 && !strcmp(v[1], "ventchk")) { ventchk(v); return 0; }
  if (c > 2 && !strcmp(v[1], "peligro")) { peligro(v); return 0; }
  if (c > 7 && !strcmp(v[1], "sin1s")) { sin1s(v); return 0; }
  if (c > 7 && !strcmp(v[1], "abazar")) { abazar(v); return 0; }
  if (c > 3 && !strcmp(v[1], "ab")) { /* ab "CINTA" EVENTOS | ab real EVENTOS */
    ll n[64]; char s2[65]; int B; en_h1 = 1;
    if (!strcmp(v[2], "real")) { ll n0[] = {2, 2, 2, 0, 5}; memcpy(n, n0, sizeof n0); strcpy(s2, "ESSS1"); B = 5; }
    else B = lee(v[2], n, s2);
    inicia(B, n, s2); ll E = atoll(v[3]);
    if (setjmp(fuera)) { printf("RESERVA reg %lld\n", reg); }
    else { ll sig = 1, cero = 0, ultcero = -1, ultvis = -1; mira_ab(act);
      for (ll e = 0; e < E; e++) { int c0 = act; ll a0 = cA; if (!salta(0)) paso(); mira_ab(c0); if (cA > a0) ultvis = reg;
        if (!act) { cero++; ultcero = reg; }
        if (getenv("MUESTRA") && e + 1 == sig) { int nb = 0; for (int i = pri; i; i = A[i].n) nb++; printf("  evento %lld reg %lld bloques %d patron global %lld\n", e + 1, reg, nb, cuentaU()); sig *= 2; } }
      printf("sin defectos %lld (ultimo %lld), patron visto por ultima vez %lld\n", cero, ultcero, ultvis); }
    printf("registros %lld  A %lld (primero %lld)  B %lld (primero %lld)\n", reg, cA, primA, cB, primB); return 0; }
  if (c > 3 && !strcmp(v[1], "traza")) { traza(v); return 0; }
  if (c > 6 && !strcmp(v[1], "barre")) { barre(v, c); return 0; }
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
