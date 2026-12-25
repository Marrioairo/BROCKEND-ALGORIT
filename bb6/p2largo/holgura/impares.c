/* Ventanas P2 largas de digito bajo 1 desde cintas bien formadas (ver ESPECIFICACION.md).
   uso: impares SEMILLA SEGUNDOS PASOS MAXLINEAS.   Salida: "W desbordes izquierda" y "ALTO ..." y resumen */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define N 4000
static const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";static int W[12],D[12],S[12];static unsigned char t[N];
static unsigned long long x;
static unsigned rn(unsigned m){x^=x<<13;x^=x>>7;x^=x<<17;return (unsigned)(x>>20)%m;}
int main(int c,char**v){x=88172645463325252ULL^(strtoull(v[1],0,10)*0x9E3779B97F4A7C15ULL);double seg=atof(v[2]);long max=atol(v[3]),lim=atol(v[4]);
 for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-'){S[i]=-1;continue;}W[i]=p[0]-'0';D[i]=p[1]=='R'?1:-1;S[i]=p[2]-'A';}
 static const char*FI[3]={"1010","1000","110"},*GI[4]={"010","110","100","1010"};
 long n=0,par=0,imp=0,alt=0,ov=0;clock_t t0=clock();char l[400],r[400];
 while((n&63)||(double)(clock()-t0)/CLOCKS_PER_SEC<seg){n++;strcpy(l,"10");int k=2+rn(7),f=rn(4);for(int i=0;i<k;i++)strcat(l,"1010");for(int i=0;i<f;i++)strcat(l,FI[rn(3)]);strcat(l,"1");
  static const char*E[3]={"010","110","100"};strcpy(r,E[rn(3)]);int J=rn(15),q=rn(8),px=rn(3);for(int i=0;i<J;i++)strcat(r,(px&&!rn(px==1?3:8))?GI[3]:GI[0]);for(int i=0;i<q;i++)strcat(r,GI[rn(4)]);strcat(r,"1");
  int nl=strlen(l),nr=strlen(r),o=N/2;memset(t,0,N);for(int i=0;i<nl;i++)t[o-nl+i]=l[i]-'0';for(int i=0;i<nr;i++)t[o+i]=r[i]-'0';
  int h=o,s=2,lo=o-nl,no=0;long ul=-99;
  for(long i=0;i<max;i++){if(h<lo){if(i-ul>40){no++;ov++;}lo=h;ul=i;if(no>8)break;}
   if(s==2&&!t[h]&&t[h+1]&&t[h+2]&&t[h-1]&&!t[h-2]&&t[h-3]){int g=h-4;while(!t[g-1]&&t[g-2]&&t[g-3])g-=3; /* 1101 leido hacia la izquierda, luego (110)^j */
     if(!t[g-1]&&t[g-2]&&!t[g-3]&&t[g-4]){imp++;if(lim-->0){printf("W %d ",no);int a=0;while(!t[a])a++;for(int y=a;y<h;y++)putchar('0'+t[y]);putchar('\n');}}else par++;}
   int b=s*2+t[h];if(S[b]<0){alt++;if(alt<=5)printf("ALTO pasos %ld desbordes %d k %d izq %s der %s\n",i,no,k,l,r);break;}
   t[h]=W[b];h+=D[b];s=S[b];if(h<20||h>N-60)break;}}
 printf("FIN semilla %s arranques %ld desbordes %ld p2 otros %ld impares %ld altos %ld\n",v[1],n,ov,par,imp,alt);}
