// c2 N MAXSTEPS SEED KMIN KMAX TMODE(margin: k>=4t+2 if 1) LROWS RROWS PONE(% digits set to 1 on left) SHOW
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L 65536
static uint8_t t[L];static uint64_t s;static uint32_t rn(uint32_t n){s^=s<<13;s^=s>>7;s^=s<<17;return (uint32_t)((s>>20)%n);}
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";int nx[12],w[12],d[12];for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-'){nx[i]=-1;w[i]=d[i]=0;}else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 long N=atol(v[1]),MX=atol(v[2]);s=88172645463325252ull^(strtoull(v[3],0,10)*0x9E3779B97F4A7C15ull);int k0=atoi(v[4]),k1=atoi(v[5]),mode=atoi(v[6]),lr=atoi(v[7]),rr=atoi(v[8]),p1=atoi(v[9]);int show=atoi(v[10]);
 long halts=0,lp=0,ovtot=0,over=0,retB=0;long hov[6]={0};long mn=1l<<60;static char ds[L],best[L];
 for(long n=0;n<N;n++){memset(t,0,L);int o=0;int T,k,nl;static int R[4096];
  nl=rn(lr+1);T=0;for(int i=0;i<nl;i++){R[i]=rn(4)==0?2:(rn(100)<(uint32_t)p1);T+=R[i]==2;}
  k=k0+rn(k1-k0+1);if(mode&&k<4*T+2)k=4*T+2+rn(4);
  int p=L/2-2000;int lo=p;
  #define P(S) for(const char*q=S;*q;q++)t[p++]=*q-'0';
  P("10")for(int i=0;i<k;i++)P("1010");o+=sprintf(ds+o,"k=%d filas=",k);
  for(int i=0;i<nl;i++){P(R[i]==2?"110":R[i]?"1010":"1000")ds[o++]=R[i]==2?'M':'0'+R[i];}
  P("1")int h=p;P("010")o+=sprintf(ds+o," der=");int nr=rn(rr+1);for(int i=0;i<nr;i++){int x=rn(7);x=x>3?x-4:x;P(x==3?"1010":x==0?"010":x==1?"110":"100")ds[o++]=x==3?'x':'0'+x;}P("1")ds[o]=0;
  int q=4;int ov=0;long i;int left=lo;int a=-1;
  for(i=0;i<MX;i++){int b=t[h];int x=q|b;
   if(a<0&&q==4&&!b&&t[h+1]&&t[h+2]&&t[h-3]){a=h;lp++;int z=0;while(!t[z])z++;if(h-z<400){printf("P ");for(int j=z;j<h;j++)putchar('0'+t[j]);putchar(' ');int y=L-1;while(!t[y])y--;for(int j=h;j<=y&&j<h+40;j++)putchar('0'+t[j]);putchar('\n');}}
   else if(a==h&&q!=4){a=-1;if(q==2)retB++;}else if(a==h)a=-1;
   if(nx[x]<0){halts++;hov[ov>5?5:ov]++;if(i<mn){mn=i;strcpy(best,ds);}if(show-->0)printf("  alto %ld ov %d %s\n",i,ov,ds);break;}
   t[h]=w[x];h+=d[x];q=nx[x];if(h<left){left=h;ov++;}if(h<3||h>L-4)break;}
  ovtot+=ov;}
 printf("%s: N %ld altos %ld (por ampliaciones izq 0,1,2,3,4,5+: %ld %ld %ld %ld %ld %ld) P2largos %ld ampliaciones %ld%s%s\n",mode?"k>=4t+2":"k libre",N,halts,hov[0],hov[1],hov[2],hov[3],hov[4],hov[5],lp,ovtot,halts?" min: ":"",halts?best:"");}
