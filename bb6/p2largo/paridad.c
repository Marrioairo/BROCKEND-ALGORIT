// tras un desbordamiento: primera vez que el motor esta en C sobre 010 con '1' a la izq. y cadena legible; lee digitos hasta la celda desfasada
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L 32768
static uint8_t t[L];static uint64_t s;static uint32_t rn(uint32_t n){s^=s<<13;s^=s>>7;s^=s<<17;return (uint32_t)((s>>20)%n);}
static struct{char k[8];int x;long c[2];}K[64];static int nk;static long otros,cur,ej=12,eo=6;static void add(char*k,int x,int e,int z,long u){int i=0;for(;i<nk;i++)if(!strcmp(K[i].k,k)&&K[i].x==x)break;if(i==nk){strcpy(K[nk].k,k);K[nk++].x=x;}K[i].c[e]++;}
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";int nx[12],w[12],d[12];for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-')nx[i]=-1;else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 long N=atol(v[1]),MX=atol(v[2]);s=88172645463325252ull^(strtoull(v[3],0,10)*0x9E3779B97F4A7C15ull);int lr=atoi(v[4]),rr=atoi(v[5]),xp=atoi(v[6]);int show=atoi(v[7]);
 long H[2][2][2]={0};long np=0,nb=0;long lows[4]={0};
 for(long n=0;n<N;n++){memset(t,0,L);static int R[999];int nl=rn(lr+1),T=0;for(int i=0;i<nl;i++){R[i]=rn(4)==0?2:(rn(100)<90);T+=R[i]==2;}
  int k=4*T+4+rn(4);if(k<14)k=14;int p=L/2-1000;
  #define P(S) for(const char*q=S;*q;q++)t[p++]=*q-'0';
  P("10")for(int i=0;i<k;i++)P("1010");for(int i=0;i<nl;i++)P(R[i]==2?"110":R[i]?"1010":"1000")P("1")int h=p;P("010")int nr=3+rn(rr);for(int i=0;i<nr;i++){int x=rn(100)<(uint32_t)xp?3:rn(3);P(x==3?"1010":x==0?"010":x==1?"110":"100")}P("1")
  int q=4,left=L/2-1000,ov=0,snap=0,a=-1;char z[300];z[0]=0;int par=0,xs=0;long i;
  for(i=0;i<MX;i++){int b=t[h],x=q|b;
   if(h<left&&!ov)ov=1;
   if(ov&&q==4&&!b&&t[h+1]&&!t[h+2]&&t[h-1]&&!t[h-2]){ // motor en 010
     int y=h+3,o=0,bad=0;par=0;xs=0;while(o<280){if(!t[y]&&t[y+1]&&!t[y+2]&&0==0){z[o++]='0';y+=3;}else if(t[y]&&t[y+1]&&!t[y+2]){z[o++]='1';par^=1;y+=3;}else if(t[y]&&!t[y+1]&&!t[y+2]&&(t[y+3]||t[y+4]||t[y+5])){z[o++]='2';y+=3;}else if(t[y]&&!t[y+1]&&t[y+2]&&!t[y+3]){z[o++]='x';xs++;y+=4;}else{bad=1;break;}}
     z[o]=0;int lowb=-1;if(!t[h-2]&&!t[h-4]&&t[h-5])lowb=t[h-3];else{int g=h-1,T=0;while(!t[g-1]&&t[g-2]&&t[g-3]){g-=3;T++;}if(T&&!t[g-1]&&!t[g-3]&&t[g-4])lowb=t[g-2];}
     int lx=-1;for(int j=0;j<o;j++)if(z[j]=='x')lx=j;int e=lx>=0?0:lowb;for(int j=lx+1;j<o;j++)e+=(z[j]=='1');
     char sl[9];for(int j=0;j<8;j++)sl[j]='0'+t[y+j];sl[8]=0;
     int limpio=1;for(int j=1;j<40;j++)if(t[y+j])limpio=0; if(!t[y])limpio=0;
     if(!limpio&&(lx>=0||(lowb>=0&&lowb<2))){char kk[8];memcpy(kk,sl,4);kk[4]=0;add(kk,lx>=0,e&1,o==0,cur);cur++;
        if((e&1)&&ej>0){ej--;printf("IMPAR caso %ld paso %ld: bajo %d digitos %s desfase %s\n",n,i,lowb,z,sl);}}
     else if(!limpio){otros++;if(eo>0){eo--;printf("OTRO ");for(int j=-16;j<16;j++)printf("%s%d",j?"":"|",t[h+j]);puts("");}}
   }
   if(ov&&a<0&&q==4&&!b&&t[h+1]&&t[h+2]&&t[h-3]){int e=h-4;int j=0;while(t[e-1]&&t[e-2]&&!t[e-0]&&0)e-=3;
     e=h-5;while(!t[e]&&t[e-1]&&t[e-2]){e-=3;j++;}int lb=(!t[e]&&!t[e-2]&&t[e-3])?t[e-1]:2;lows[lb]++;np++;if(snap==2&&show>-999&&lb<2){H[R[998]^R[997]][R[996]>0][lb]++;}
     if(show>0)printf("   P2 largo: bajo %d, bloques %d (paso %ld)\n",lb,j,i);break;}
   if(nx[x]<0){printf("ALTO\n");break;}t[h]=w[x];h+=d[x];q=nx[x];if(h<3||h>L-9)break;}}
 for(int i=0;i<nk;i++)printf("desfase %s %s par %ld impar %ld\n",K[i].k,K[i].x?"con x":"sin x",K[i].c[0],K[i].c[1]);printf("otros %ld\n",otros);printf("P2 %ld bajo0 %ld bajo1 %ld otra %ld\n",np,lows[0],lows[1],lows[2]);
}
