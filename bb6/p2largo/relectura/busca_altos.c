/* Busca altos partiendo de cintas con forma: 1 0 (1010)^k filas 1 [010] contador 1 ; k >= 4t+2. Uso: altos parte nparte pasos */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";
static int W[12],D[12],S[12];
#include <time.h>
#define N 40000
static unsigned char t[N];
static long corre(const char*l,const char*r,long max,int*lo,int*hi){
  static int a=0,b=N-1; memset(t+a,0,b-a+1);
  int o=N/2;int nl=strlen(l),nr=strlen(r);for(int i=0;i<nl;i++)t[o-nl+i]=l[i]-'0';for(int i=0;i<nr;i++)t[o+i]=r[i]-'0';
  int h=o,q=2;a=o-nl;b=o+nr;long s;
  for(s=0;s<max;s++){int k=q*2+t[h];if(S[k]<0)break;t[h]=W[k];h+=D[k];q=S[k];if(h<a){a=h;if(a<10)return -2;}if(h>b){b=h;if(b>N-10)return -2;}}
  *lo=a-(o-nl);*hi=b;return s<max?s:-1;}
int main(int c,char**v){int p=atoi(v[1]),np=atoi(v[2]);long max=atol(v[3]);int kmax=atoi(v[4]),nf=atoi(v[5]),nd=atoi(v[6]);
 for(int i=0;i<12;i++){const char*x=M+3*i;if(x[0]=='-'){S[i]=-1;continue;}W[i]=x[0]-'0';D[i]=x[1]=='R'?1:-1;S[i]=x[2]-'A';}
 unsigned long long x=88172645463325252ULL+p*7919ULL*1000003ULL+np;
#define RN(m) (x^=x<<13,x^=x>>7,x^=x<<17,(x>>11)%(m))
 const char*F[3]={"1010","1000","110"},*G[4]={"010","110","100","1010"},*E[4]={"010","110","000","100"};
 long n=0,alt=0;time_t t0=time(0);
 while((n&1023)||time(0)-t0<np){n++;
  char l[4000]="10",r[400]="",fi[200]="";int f=RN(nf+1),tt=0;
  for(int i=0;i<f;i++){int q=RN(3);strcat(fi,F[q]);tt+=q==2;}
  int k=4*tt+2+RN(kmax);for(int i=0;i<k;i++)strcat(l,"1010");strcat(l,fi);strcat(l,"1");
  strcat(r,E[RN(4)]);int d=RN(nd+1);for(int i=0;i<d;i++)strcat(r,G[RN(4)]);strcat(r,"1");
  int a,b;long s=corre(l,r,max,&a,&b);
  if(s>=0){alt++;if(alt<=4)printf("ALTO k=%d filas=%s derecha=%s pasos=%ld celdas_izq_nuevas=%d\n",k,*fi?fi:"-",r,s,-a);}
 }
 printf("parte %d: probadas %ld, altos %ld\n",p,n,alt);}
