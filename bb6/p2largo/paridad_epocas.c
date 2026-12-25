// sigue varias epocas; en cada P2 largo: bit bajo, y ultimo estado motor desfasado (paridad), nº de desbordamiento
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L 32768
static uint8_t t[L];static uint64_t s;static uint32_t rn(uint32_t n){s^=s<<13;s^=s>>7;s^=s<<17;return (uint32_t)((s>>20)%n);}
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";int nx[12],w[12],d[12];for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-')nx[i]=-1;else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 long N=atol(v[1]),MX=atol(v[2]);s=88172645463325252ull^(strtoull(v[3],0,10)*0x9E3779B97F4A7C15ull);int kmin=atoi(v[4]),kv=atoi(v[5]);
 static long C[4][3][3];int ej=5;long tot=0;
 for(long n=0;n<N;n++){memset(t,0,L);int nl=rn(5),p=L/2-600;char l0[400];int o0=p;
  #define P(S) for(const char*q=S;*q;q++)t[p++]=*q-'0';
  P("10")int k=kmin+rn(kv);for(int i=0;i<k;i++)P("1010");for(int i=0;i<nl;i++){int x=rn(10);P(x<3?"110":x<9?"1010":"1000")}P("1")int h=p;P("010")int nr=1+rn(6);for(int i=0;i<nr;i++){int x=rn(7);P(x==6?"1010":x%3==0?"010":x%3==1?"110":"100")}P("1")
  int q=4,left=o0,ov=0,ls=2,np=0;long desde=0;char ult[60]="";
  for(long i=0;i<MX;i++){int b=t[h],x=q|b;
   if(h<left){ov++;left=h;ls=2;np=0;desde=i;}
   if(q==4&&!b&&t[h+1]){
    if(!t[h+2]&&t[h-1]&&!t[h-2]){int g=h-1;while(!t[g-1]&&t[g-2]&&t[g-3])g-=3;int lb=(!t[g-1]&&!t[g-3]&&t[g-4])?t[g-2]:-1;
      int y=h+3,e=0,lx=0,des=0;for(;;){if(!t[y]&&t[y+1]&&!t[y+2])y+=3;else if(t[y]&&t[y+1]&&!t[y+2]){e^=1;y+=3;}else if(t[y]&&!t[y+1]&&!t[y+2]){int z=0;for(int j=1;j<30;j++)z|=t[y+j];if(!z)break;y+=3;}else if(t[y]&&!t[y+1]&&t[y+2]&&!t[y+3]){lx=1;e=0;y+=4;}else{for(int j=0;j<30;j++)des|=t[y+j];break;}}
      if(des&&!(t[y]&&t[y+1]&&t[y+2])){ls=lx?e:lb<0?2:(e^lb);for(int j=0;j<50;j++)ult[j]='0'+t[h-25+j];}}
    else if(t[h+2]&&t[h-1]&&!t[h-2]&&t[h-3]){int g=h-4;while(!t[g-1]&&t[g-2]&&t[g-3])g-=3;int lb=(!t[g-1]&&!t[g-3]&&t[g-4])?t[g-2]:2;C[ov>3?3:ov][ls][lb]++;np++;tot++;
      if((lb==1||ls==1)&&ej>0){ej--;printf("n%ld k%d desb %d (hace %ld) P2 num %d bajo %d paridad %d: ",n,k,ov,i-desde,np,lb,ls);for(int j=-40;j<12;j++)printf("%s%d",j?"":"|",t[h+j]);printf("  ult %s\n",ult);}}}
   if(nx[x]<0){printf("ALTO\n");break;}t[h]=w[x];h+=d[x];q=nx[x];if(h<9||h>L-99)break;}}
 printf("P2 %ld\n",tot);for(int o=0;o<4;o++)for(int a=0;a<3;a++)for(int b=0;b<3;b++)if(C[o][a][b])printf("desb %d paridad previa %d bajo %d: %ld\n",o,a,b,C[o][a][b]);}
