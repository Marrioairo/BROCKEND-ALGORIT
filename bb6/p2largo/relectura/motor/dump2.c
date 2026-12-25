/* Por cada desbordamiento: la cinta en el ultimo inicio de motor anterior (C en la celda B de la palabra, 1 a su
   izquierda, palabra en {010,110,000,100}). Imprime "run i pre right" con pre = celdas desde el primer 1 hasta B-2,
   right = celdas desde B hasta el ultimo 1. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L (1<<21)
static int KMIN=10,TMAX=3;
static uint8_t t[L];static uint64_t s;static uint32_t rn(uint32_t n){s^=s<<13;s^=s>>7;s^=s<<17;return (uint32_t)((s>>20)%n);}
static char buf[2][1<<17];static int hb[2];
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";int nx[12],w[12],d[12];
 for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-')nx[i]=-1;else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 long MX=atol(v[1]);int modo=atoi(v[2]);s=88172645463325252ull^(strtoull(v[3],0,10)*0x9E3779B97F4A7C15ull);int N=atoi(v[4]);if(c>5){KMIN=atoi(v[5]);TMAX=atoi(v[6]);}
 for(int run=0;run<N;run++){memset(t,0,L);int h=L/2,q=0,hi=h;
  if(modo==1){int p=L/2-3000;
   #define P(S) for(const char*qq=S;*qq;qq++)t[p++]=*qq-'0';
   P("10")int k=KMIN+rn(5);for(int i=0;i<k;i++)P("1010");int nl=4+rn(10);int nb=0;for(int i=0;i<nl;i++){int x=rn(10);if(x<3&&nb<TMAX){nb++;P("110")}else if(x<9){P("1010")}else{P("1000")}}P("1")h=p;P("010")int nr=2+rn(10);for(int i=0;i<nr;i++){int x=rn(8);P(x<3?"010":x==3?"1010":x<6?"110":"100")}P("1") q=4;hi=p;}
  int left=h;for(int y=0;y<L;y++)if(t[y]){left=y;break;}
  long tov=-1000,lastsnap=-1;int cur=0,have=0,nov=0;
  for(long i=0;i<MX;i++){int b=t[h],x=q|b;
   if(h>hi)hi=h;
   if(h<left){left=h;if(i-tov>200){nov++;if(have){printf("%d %d %s\n",run,nov,buf[cur]);fflush(stdout);}have=0;}tov=i;}
   if(q==4&&t[h-1]&&i-tov>100){int c0=t[h],c1=t[h+1],c2=t[h+2];
     if((!c0&&c1&&!c2)||(c0&&c1&&!c2)||(!c0&&!c1&&!c2)||(c0&&!c1&&!c2)){
      int lo=left;while(!t[lo])lo++;int e=hi+2;while(e>h&&!t[e])e--;
      if(h-1-lo<60000&&e-h<60000){char*o=buf[cur];int k=0;for(int y=lo;y<=h-2;y++)o[k++]='0'+t[y];o[k++]=' ';for(int y=h;y<=e;y++)o[k++]='0'+t[y];o[k]=0;have=1;}}}
   if(nx[x]<0){printf("ALTO\n");break;}t[h]=w[x];h+=d[x];q=nx[x];if(h<9||h>L-9)break;}}
}
