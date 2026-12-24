/* hist.c — copia de macro.c de la fase 4 con contadores de eventos por octava de registros (H3).
 * uso: hist largo EVENTOS */
/* macro.c — 3006 por registros E (fase 3).  Un registro cuesta O(1).
 * uso: macro ver N            imprime los N primeros registros (celdas), sin saltos
 *      macro fin N            como ver, con saltos, solo la cinta del registro N o el primero despues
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
static void para(const char *m) { printf("REGLA QUE FALTA: %s en registro %lld\n", m, reg); exit(4); }
static ll cu[10][70]; static int L2(void){ll r=reg;int k=0;while(r>1){r/=2;k++;}return k;}
#define C(k) cu[k][L2()]++
static int fin2; /* 1: el registro intermedio "0 1 1" va antes del estado guardado */
static void extremo(void) {
  int z = ult;
  if (A[z].v >= 2) A[z].v -= 2;
  else if (A[z].v == 1) { C(0); int w = A[z].p; quita(z); A[w].v += 2; }
  else { C(1); if (act && A[act].s == '1') { C(2); nmal++; if (nmal <= 20) printf("CONGELA 1 en registro %lld\n", reg); }
    A[z].s = '0'; A[z].v = 2; A[z].pd = act; act = z; reg++; fin2 = 1; }
}
static void paso(void) {
  fin2 = 0; reg++;
  C(9); int d = act, solo = d ? d == ult : pri == ult; ll Y;
  if (!d) {
    int i = nuevo(2, 'E'); A[pri].s = 'S'; mete_antes(i, pri); extremo(); return;
  }
  Y = solo ? A[d].v : A[d].v + 2;
  int P = A[d].p, Q = A[P].p; ll x = A[P].v; char s = A[P].s;
  if (A[d].s == '1') {
    if (x == 0 && s == '1') { C(3); A[Q].v += Y + 2; act = A[P].pd; quita(P); quita(d); }
    else { A[d].s = '0'; A[d].v = Y + 1; }
  } else if (x >= 2) { A[P].v = x - 2; A[d].s = '1'; A[d].v = Y + 3; }
  else if (x == 1) {
    if (s == 'S') { A[P].s = '0'; A[P].v = 0; A[P].pd = A[d].pd; A[d].pd = P; A[d].s = '1'; A[d].v = Y + 4; }
    else if (s == '0') { C(4); A[Q].v += Y + 3; act = A[P].pd; quita(P); quita(d); }
    else if (s == 'E') { C(5); A[P].v = Y + 3; act = 0; quita(d); }
    else { C(7); if (!A[Q].v) para("0 1 1 0"); A[Q].v--; A[P].v = 3; A[P].s = '0'; act = P; A[d].s = 'S'; A[d].v = Y - 2 + 2 * solo; if (solo) { extremo(); return; } }
  } else {
    if (s == 'S') {
      A[P].s = '0'; A[P].pd = A[d].pd;
      int u = nuevo(0, '1'), w = nuevo(2, '1'); mete_antes(u, d); mete_antes(w, d);
      A[u].pd = P; A[w].pd = u; act = w; A[d].s = 'S'; A[d].v = solo ? Y : Y - 2; if (solo) { extremo(); return; }
    } else if (s == '0') {
      A[d].s = 'S'; A[d].v = solo ? Y : Y - 2;
      if (A[Q].v) { A[Q].v--; A[P].s = '1'; A[P].v = 2; act = P; }
      else if (A[Q].s == 'S') { C(8); A[Q].s = '0'; A[Q].pd = A[P].pd; A[P].pd = Q; A[P].s = '1'; A[P].v = 3; act = P; }
      else if (A[Q].s == '0') { C(6); int c = A[Q].p; A[c].v += 2; act = A[Q].pd; quita(P); quita(Q); }
      else para("1 0 0 0 0");
      if (solo) { extremo(); return; }
    } else para(s == '1' ? "1 0 0" : "borde 0 0");
  }
  if (act && !A[act].p) para("defecto en el borde");
  /* borde: bloque 0 seguido de 0 es cinta en blanco */
  if (A[pri].v == 0 && A[pri].n && A[A[pri].n].s == '0') { int b = pri; if (act == A[b].n) act = 0; quita(b); A[pri].s = 'E'; }
  if (!solo) extremo();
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
int main(int c, char **v) {
  if (c < 3) return 2;
  ll M = atoll(v[2]); A = malloc(sizeof(Nodo) * (size_t)cap); setvbuf(stdout, 0, _IOFBF, 1 << 16);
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
    printf("log2reg z=1 nace congela1 fusion101 fusion010 borde1 fus0000 110 S000 pasos\n");for(int k=0;k<62;k++)if(cu[9][k]){printf("%2d",k);for(int j=0;j<10;j++)printf(" %lld",cu[j][k]);puts("");}
    printf("FIN eventos %lld registro %lld bloques %d congela1 %lld\n", e, reg, bl, nmal);
  }
  return 0;
}
