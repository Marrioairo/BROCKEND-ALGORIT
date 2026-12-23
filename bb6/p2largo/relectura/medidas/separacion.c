/* En cada desbordamiento: k = digitos 1 del tramo alto (1010 seguidos tras el 10 del extremo), z = tokens iniciales
   0 o x del contador derecho (tras la palabra del motor), y ciclos del motor hasta el siguiente desbordamiento. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L 65536
static uint8_t t[L];static uint64_t s;static uint32_t rn(uint32_t n){s^=s<<13;s^=s>>7;s^=s<<17;return (uint32_t)((s>>20)%n);}
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";int nx[12],w[12],d[12];
 for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-')nx[i]=-1;else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 long N=atol(v[1]),MX=atol(v[2]);s=88172645463325252ull^(strtoull(v[3],0,10)*0x9E3779B97F4A7C15ull);
 static long mg[40][40],cnt[40][40];for(int a=0;a<40;a++)for(int b=0;b<40;b++)mg[a][b]=1L<<60;long alt=0;
 for(long n=0;n<N;n++){memset(t,0,L);int p=L/2-1500;int o0=p;
  #define P(S) for(const char*q=S;*q;q++)t[p++]=*q-'0';
  P("10")int k=2+rn(5);for(int i=0;i<k;i++)P("1010");int nl=rn(3);for(int i=0;i<nl;i++){int x=rn(10);P(x<2?"110":x<8?"1010":"1000")}P("1")int h=p;P("010")int nr=1+rn(10);for(int i=0;i<nr;i++){int x=rn(9);P(x<4?"010":x==4?"1010":x<7?"110":"100")}P("1")
  int q=4,left=o0;long ciclos=0,tov=-1000;int kk=-1,zz=-1,pend=0;
  for(long i=0;i<MX;i++){int b=t[h],x=q|b;
   if(h<left){left=h;if(i-tov>200){if(pend&&kk<40&&zz<40){cnt[kk][zz]++;if(ciclos<mg[kk][zz])mg[kk][zz]=ciclos;}
      /* k: desde el extremo izquierdo */ int y=left;while(!t[y])y++; /* y en el primer 1 */ int ko=0;y+=2;while(t[y]&&!t[y+1]&&t[y+2]&&!t[y+3]){ko++;y+=4;} kk=ko;pend=1;ciclos=0;zz=-1;}
     tov=i;}
   if(q==4&&!b&&t[h+1]&&!t[h+2]&&t[h-1]&&!t[h-2]){ciclos++;
     if(zz<0&&i-tov>0){int y=h+3,z=0;for(;;){if(!t[y]&&t[y+1]&&!t[y+2]){z++;y+=3;}else if(t[y]&&!t[y+1]&&t[y+2]&&!t[y+3]){z++;y+=4;}else break;}zz=z;}}
   if(nx[x]<0){alt++;break;}t[h]=w[x];h+=d[x];q=nx[x];if(h<9||h>L-99)break;}}
 printf("altos %ld\n",alt);
 for(int a=0;a<40;a++)for(int b=0;b<40;b++)if(cnt[a][b]>=3)printf("k=%2d z=%2d  casos %6ld  ciclos minimos al siguiente desbordamiento %ld\n",a,b,cnt[a][b],mg[a][b]);}
