/* Un paso del adversario (ESPECIFICACION.md). Entrada: una linea "pre right" (foto: C en la primera celda de right).
   Uso: ./elige M SEMILLA N W OBJ < foto     M=0: la cinta sin tocar. OBJ: 0 ex, 1 phi, 2 min phi_j, c>=100: d - (c/100) t.
   Salida: "VAR objetivo 1000phi 1000min_phi_j k t d" por variante legible, "ALTO" por variante que se detiene, "ILEG" si no se lee, y al
   final "T paso lo pos estado 0 celdas" con la cinta elegida (coordenadas: la primera celda de pre es LO). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L (1<<16)
#define O 8000
static uint8_t t[L],b0[L],bt[L];static long vc[L];static char pre[L],ri[L];static int nx[12],w[12],d[12];
static uint64_t s;static uint32_t rn(uint32_t n){s^=s<<13;s^=s>>7;s^=s<<17;return (uint32_t)((s>>20)%n);}
static int h,q,obj;static int tk[4096],mj[4096];
/* corre n pasos; si par>=0 se para en la ultima... devuelve paso de la ultima visita en C a e con 1 a la izquierda */
static long corre(long n,int cuenta,int e){long ult=-1;for(long i=0;i<n;i++){int x=q|t[h];if(q==4){if(cuenta)vc[h]++;if(h==e&&t[h-1])ult=i;}
  if(nx[x]<0)return -2;t[h]=w[x];h+=d[x];q=nx[x];if(h<50||h>L-50)return -3;}return ult;}
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";
 for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-')nx[i]=-1;else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 int m=atoi(v[1]);s=88172645463325252ull^(strtoull(v[2],0,10)*0x9E3779B97F4A7C15ull);int N=atoi(v[3]);long W=atol(v[4]);obj=c>5?atoi(v[5]):0;
 if(scanf("%65000s %65000s",pre,ri)!=2)return 1;int np=strlen(pre),nr=strlen(ri);
 long mejor=1L<<40;int bh=0,hay=0;const char*TK[4]={"010","110","100","1010"};
 for(int r=0;r<(m?m:1);r++){memset(t,0,L);for(int i=0;i<np;i++)t[O+i]=pre[i]-'0';t[O+np]=1;int e0=O+np+1,z=e0;
  for(int i=0;i<3;i++)t[z++]=ri[i]-'0';int j=3;
  if(m){int k=0;for(;k<N&&j<nr-4;k++){if(!strncmp(ri+j,"1010",4))j+=4;else if(!strncmp(ri+j,"010",3)||!strncmp(ri+j,"110",3)||!strncmp(ri+j,"100",3))j+=3;else break;}
   int sesgo=rn(4);
   if(r<m/2||!hay)for(int i=0;i<k;i++){int a=rn(5);tk[i]=a==4?sesgo:a;}
   else{memcpy(tk,mj,sizeof tk);for(int i=1+rn(3);i;i--)tk[rn(rn(2)?k:12)]=rn(4);}
   for(int i=0;i<k;i++)for(const char*p=TK[tk[i]];*p;p++)t[z++]=*p-'0';}
  for(;j<nr;j++)t[z++]=ri[j]-'0';
  memcpy(b0,t,L);h=e0;q=4;memset(vc,0,sizeof vc);
  if(corre(W/2,0,-1)==-2){puts("ALTO");continue;}
  if(corre(W/2,1,-1)==-2){puts("ALTO");continue;}
  int e=0;for(int y=0;y<L;y++)if(vc[y]>vc[e])e=y;
  memcpy(t,b0,L);h=e0;q=4;long u=corre(W,0,e);if(u<0){puts("ILEG");continue;}
  memcpy(t,b0,L);h=e0;q=4;corre(u,0,-1);
  /* estructura y ex, desde el extremo lejano */
  int y=0;while(!t[y])y++;y+=2;long ex=0,mn=1L<<40;int k=0,nt=0,nd=0,det=0,mal=0;long fm=1L<<40;
  while(y<e-1){if(t[y]&&t[y+1]&&!t[y+2]&&y+3<=e-1){if(!nt)k=nd;nt++;ex-=4;if(ex<mn)mn=ex;if(1000L*nd-1585L*nt<fm)fm=1000L*nd-1585L*nt;det=1;y+=3;}
    else if(t[y]&&!t[y+1]&&!t[y+3]&&y+4<=e-1){if(!det)ex++;nd++;det=0;y+=4;}else{mal=(y<e-5);break;}}
  if(mal){puts("ILEG");continue;}if(!nt){k=nd;mn=ex;}long fi=1000L*nd-1585L*nt;if(fm>fi)fm=fi;long pt=obj>=100?1000L*nd-10L*obj*nt:obj==0?ex:obj==1?fi:fm*1000+fi/1000;
  printf("VAR %ld %ld %ld %d %d %d\n",pt,fi,fm,k,nt,nd);
  if(pt<mejor){mejor=pt;memcpy(mj,tk,sizeof tk);memcpy(bt,t,L);bh=h;hay=1;}}
 if(!hay){puts("NADA");return 0;}
 int a=0,z=L-1;while(!bt[a])a++;while(!bt[z])z--;printf("T 1000 %d %d C 0 ",a-O,bh-O);for(int y=a;y<=z;y++)putchar('0'+bt[y]);putchar('\n');}
