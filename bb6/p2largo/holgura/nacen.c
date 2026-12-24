/* Tiempo del ultimo P2 largo tras un desbordamiento alineado (ESPECIFICACION.md).
   uso: nacen SEMILLA CASOS PASOS N1 N2   |   nacen -t PRE DERECHA PASOS (un caso) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define N 6000
static const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";static int W[12],D[12],S[12];static unsigned char t[N];
static unsigned long long x;static unsigned rn(unsigned m){x^=x<<13;x^=x>>7;x^=x<<17;return (unsigned)(x>>20)%m;}
static long ov,p2,npend,vis;static int alto,np2;
/* al final: npend = 1 si en el ultimo motor (C, 1 a la izquierda, palabra 010/110/100) la derecha no es alineada */
static int alineada(int i,int z){while(i<=z){if(t[i]&&!t[i+1]&&t[i+2]&&!t[i+3])i+=4;else if(!t[i+2]&&(t[i]||t[i+1]))i+=3;else return z-i<=1;}return 1;}
static void corre(const char*l,const char*r,long max){int nl=strlen(l),nr=strlen(r),o=N/3;memset(t,0,N);for(int i=0;i<nl;i++)t[o-nl+i]=l[i]-'0';for(int i=0;i<nr;i++)t[o+i]=r[i]-'0';
 int h=o,s=2,lo=o-nl,z=o+nr;ov=-1;p2=0;np2=0;alto=0;npend=-1;
 for(long i=0;i<max;i++){if(h<lo&&ov<0)ov=i;if(h>z)z=h;
  if(s==2&&ov>=0&&t[h-1]){if(!t[h]&&t[h+1]&&t[h+2]&&!t[h-2]&&t[h-3]){p2=i-ov;np2++;}
    if(i>max-max/8&&!t[h+2]&&(t[h]||t[h+1])){int e=z;while(e>h&&!t[e])e--;npend=!alineada(h+3,e);}}
  int b=s*2+t[h];if(S[b]<0){alto=1;return;}t[h]=W[b];h+=D[b];s=S[b];if(h<20||h>N-60)return;}}
int main(int c,char**v){for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-'){S[i]=-1;continue;}W[i]=p[0]-'0';D[i]=p[1]=='R'?1:-1;S[i]=p[2]-'A';}
 if(!strcmp(v[1],"-t")){corre(v[2],v[3],atol(v[4]));printf("desborda %ld ultimo P2 tras %ld (n %d) pendiente %ld alto %d\n",ov,p2,np2,npend,alto);return 0;}
 x=88172645463325252ULL^(strtoull(v[1],0,10)*0x9E3779B97F4A7C15ULL);long casos=atol(v[2]),max=atol(v[3]);
 static const char*FI[3]={"1010","1000","110"},*GI[4]={"010","110","100","1010"},*E[3]={"010","110","100"};char l[400],r[400],bl[400],br[400];
 for(int n=atoi(v[4]);n<=atoi(v[5]);n+=2){long mx=0,pe=0,sin=0,nd=0;int al=0,mj=0;
  for(long q=0;q<casos;q++){strcpy(l,"10");for(int i=0;i<34;i++)strcat(l,"1010");int f=rn(6);for(int i=0;i<f;i++)strcat(l,FI[rn(3)]);strcat(l,"1");
   strcpy(r,E[rn(3)]);int J=rn(n+1),px=rn(4);for(int i=0;i<J;i++)strcat(r,(px==1?rn(2):px==2?!rn(6):px==3?(i&1):0)?GI[3]:GI[0]);for(int i=J;i<n;i++)strcat(r,GI[rn(4)]);strcat(r,"1");
   corre(l,r,max);if(ov<0){nd++;continue;}if(alto){al++;printf("ALTO %s %s\n",l,r);}if(npend>0){pe++;if(pe<=2)printf("PEND %s %s\n",l+138,r);}if(npend<0)sin++;
   if(p2>mx){mx=p2;mj=J;strcpy(bl,l);strcpy(br,r);}}
  printf("n %2d casos %ld sin desborde %ld max tiempo ultimo P2 %ld (J %d) pend %ld sin lectura %ld altos %d  peor %s | %s\n",n,casos,nd,mx,mj,pe,sin,al,bl+138,br);fflush(stdout);}}
