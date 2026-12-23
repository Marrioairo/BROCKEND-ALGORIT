/* Busqueda dirigida de altos desde cintas bien formadas (contador derecho ALINEADO, k >= 4t+2). Guarda los arranques que
   dan un P2 largo con digito bajo 1 (paridad impar) y los muta. uso: dirigida semilla segundos pasos */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define N 6000
typedef struct{int k,f,d;char F[8],G[24];}A;
static const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";static int W[12],D[12],S[12];static unsigned char t[N];
static unsigned long long x;
#define RN(m) ((x^=x<<13,x^=x>>7,x^=x<<17,(x>>20))%(m))
static const char*FI[3]={"1010","1000","110"},*GI[4]={"010","110","100","1010"};
static int texto(A*a,char*l,char*r){int tt=0;strcpy(l,"10");for(int i=0;i<a->f;i++)tt+=a->F[i]==2;if(a->k<4*tt+2)a->k=4*tt+2;
 for(int i=0;i<a->k;i++)strcat(l,"1010");for(int i=0;i<a->f;i++)strcat(l,FI[(int)a->F[i]]);strcat(l,"1");strcpy(r,"010");for(int i=0;i<a->d;i++)strcat(r,GI[(int)a->G[i]]);strcat(r,"1");return tt;}
/* devuelve pasos si alto, -1 si no; *imp = nº de P2 largos impares; *ov desbordamientos */
static int nuevo;static double runf;static long wt[64],ult,left2;static long FR[21],pend[64];static int npe;static double mejorf;static int wo[64],wd[64],wl[64],nw;
static long corre(A*a,long max,int*imp,int*ov){char l[600],r[200];texto(a,l,r);int nl=strlen(l),nr=strlen(r),o=N/2;memset(t,0,N);
 for(int i=0;i<nl;i++)t[o-nl+i]=l[i]-'0';for(int i=0;i<nr;i++)t[o+i]=r[i]-'0';int h=o,q=2,left=o-nl;*imp=0;*ov=0;nw=0;npe=0;nuevo=0;runf=0;ult=-99;
 for(long s=0;s<max;s++){if(h<left){if(s-ult>40){++*ov;for(int i=0;i<npe;i++){double f=(double)(pend[i]-ult)/(s-ult);FR[(int)(f*20)]++;if(f>mejorf){mejorf=f;nuevo=1;}if(f>runf)runf=f;}npe=0;}left2=left;left=h;ult=s;}
  if(q==2&&!t[h]&&t[h+1]&&t[h+2]&&t[h-1]&&!t[h-2]&&t[h-3]){int g=h-4;while(!t[g-1]&&t[g-2]&&t[g-3])g-=3;if(!t[g-1]&&!t[g-3]&&t[g-4]&&t[g-2]){++*imp;if(npe<64)pend[npe++]=s;if(nw<64){wt[nw]=s-ult;wo[nw]=*ov;wd[nw]=h-left;wl[nw++]=left2-left;}}}
  int k=q*2+t[h];if(S[k]<0)return s;t[h]=W[k];h+=D[k];q=S[k];if(h<20||h>N-60)return -1;}
 return -1;}
static A azar(){A a;a.k=2+RN(5);a.f=RN(4);a.d=3+RN(20);for(int i=0;i<8;i++)a.F[i]=RN(3);for(int i=0;i<24;i++)a.G[i]=RN(10)<7?2:RN(4);return a;}
int main(int c,char**v){x=88172645463325252ULL^(strtoull(v[1],0,10)*0x9E3779B97F4A7C15ULL);int seg=atoi(v[2]);long max=atol(v[3]);
 for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-'){S[i]=-1;continue;}W[i]=p[0]-'0';D[i]=p[1]=='R'?1:-1;S[i]=p[2]-'A';}
 static A pool[4096];static int sc[4096];int np=0;long n=0,odd=0,alt=0;time_t t0=time(0);
 while((n&255)||time(0)-t0<seg){n++;A a;if(0){a=pool[RN(np)];int m=1+RN(3);while(m--){int z=RN(5);if(z==0)a.k=2+RN(4);else if(z==1&&a.f)a.F[RN(a.f)]=RN(3);else if(z==2){a.d+=RN(3);a.d--;if(a.d<0)a.d=0;if(a.d>23)a.d=23;}else if(a.d)a.G[RN(a.d)]=RN(4);}}else a=azar();
  int imp,ov;long s=corre(&a,max,&imp,&ov);
  if(imp){odd++;if(nuevo){char l[600],r[200];texto(&a,l,r);printf("fraccion %.3f %s|%s\n",mejorf,l,r);}int sv=(int)(runf*10000);if(np<512){sc[np]=sv;pool[np++]=a;}else{int j=RN(512),j2=RN(512);if(sc[j2]<sc[j])j=j2;if(sv>=sc[j]){pool[j]=a;sc[j]=sv;}}}
  if(s>=0){alt++;if(alt<=3){char l[600],r[200];texto(&a,l,r);printf("ALTO pasos %ld desbordes %d izquierda %s derecha %s\n",s,ov,l,r);fflush(stdout);}}}
 printf("semilla %s: arranques %ld, con P2 impar %ld, altos %ld\n",v[1],n,odd,alt);puts("fraccion (de 5 en 5 %):");for(int i=0;i<21;i++)printf(" %ld",FR[i]);puts("");}