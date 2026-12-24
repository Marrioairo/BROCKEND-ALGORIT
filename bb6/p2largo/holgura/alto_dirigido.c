/* Altos desde cintas bien formadas con prefijo largo de ceros (ESPECIFICACION.md).
   uso: alto_dirigido SEMILLA SEGUNDOS K1 K2 MAXDESB   |   -t IZQ DER PASOS [ESTADO] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define N 1600
static const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";static int W[12],D[12],S[12];static unsigned char t[N];
static unsigned long long x;static unsigned rn(unsigned m){x^=x<<13;x^=x>>7;x^=x<<17;return (unsigned)(x>>20)%m;}
static long H[12][2];static int no,imp;
static int s0=2;
static long corre(const char*l,const char*r,long max,int mo){int nl=strlen(l),nr=strlen(r),o=N/2;memset(t,0,N);for(int i=0;i<nl;i++)t[o-nl+i]=l[i]-'0';for(int i=0;i<nr;i++)t[o+i]=r[i]-'0';
 int h=o,s=s0,lo=o-nl;long ul=-99;no=0;imp=0;
 for(long i=0;i<max;i++){if(h<lo){if(i-ul>40&&++no>mo)return -1;lo=h;ul=i;}
  if(s==2&&!t[h]&&t[h+1]&&t[h+2]&&t[h-1]&&!t[h-2]&&t[h-3]){int g=h-5;while(!t[g]&&t[g-1]&&t[g-2])g-=3;int b=!t[g]&&t[g-1]&&!t[g-2]&&t[g-3];imp+=b;H[no<11?no:11][b]++;}
  int b=s*2+t[h];if(S[b]<0)return i;t[h]=W[b];h+=D[b];s=S[b];if(h<12||h>N-12)return -1;}return -1;}
int main(int c,char**v){for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-'){S[i]=-1;continue;}W[i]=p[0]-'0';D[i]=p[1]=='R'?1:-1;S[i]=p[2]-'A';}
 if(!strcmp(v[1],"-t")){if(c>5)s0=v[5][0]-'A';long r=corre(v[2],v[3],atol(v[4]),1<<30);printf("alto en %ld, desbordes %d, impares %d\n",r,no,imp);return 0;}
 x=88172645463325252ULL^(strtoull(v[1],0,10)*0x9E3779B97F4A7C15ULL);double seg=atof(v[2]);int k1=atoi(v[3]),k2=atoi(v[4]),mo=atoi(v[5]);
 static const char*FI[3]={"1010","1000","110"},*GI[4]={"010","110","100","1010"},*E[3]={"010","110","100"};char l[300],r[300];long n=0,al=0,ni=0;clock_t t0=clock();
 while((n&255)||(double)(clock()-t0)/CLOCKS_PER_SEC<seg){n++;int k=k1+rn(k2-k1+1),f=rn(5),tt=0;strcpy(l,"10");for(int i=0;i<k;i++)strcat(l,"1010");for(int i=0;i<f;i++){int q=rn(3);tt+=q==2;strcat(l,FI[q]);}strcat(l,"1");
  strcpy(r,E[rn(3)]);int a=rn(3),J=1+rn(k+3),q=1+rn(5);for(int i=0;i<a;i++)strcat(r,GI[rn(4)]);for(int i=0;i<J;i++)strcat(r,GI[rn(12)?0:3]);for(int i=0;i<q;i++)strcat(r,GI[rn(4)]);strcat(r,"1");
  long w=corre(l,r,3000000,mo);ni+=imp>0;if(w>=0){al++;if(al<=6)printf("ALTO %ld desb %d impares %d k %d %s %s\n",w,no,imp,k,l,r);}}
 printf("FIN %s arranques %ld con impar %ld altos %ld | P2 por desborde (pares/impares):",v[1],n,ni,al);for(int i=0;i<12;i++)printf(" %ld/%ld",H[i][0],H[i][1]);puts("");}
