/* En cada desbordamiento: estado del contador derecho en el ultimo instante de motor antes y en el primero despues.
   Estado = alineado | desfase (patron de 4 celdas) con paridad P = digito bajo de la cadena + digitos hasta el desfase. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L 65536
static uint8_t t[L];static uint64_t s;static uint32_t rn(uint32_t n){s^=s<<13;s^=s>>7;s^=s<<17;return (uint32_t)((s>>20)%n);}
typedef struct{int des,P,nd;char pat[8];}E;
static E lee(int h){E e={0,0,0,""};int g=h-1;while(!t[g-1]&&t[g-2]&&t[g-3])g-=3;int lb=(!t[g-1]&&!t[g-3]&&t[g-4])?t[g-2]:-1;
 int y=h,p=0,lx=0;for(;;){if(!t[y]&&t[y+1]&&!t[y+2]){y+=3;e.nd++;}else if(t[y]&&t[y+1]&&!t[y+2]){p^=1;y+=3;e.nd++;}
  else if(t[y]&&!t[y+1]&&!t[y+2]){int z=0;for(int j=1;j<30;j++)z|=t[y+j];if(!z)break;y+=3;e.nd++;}
  else if(t[y]&&!t[y+1]&&t[y+2]&&!t[y+3]){lx=1;p=0;y+=4;}
  else{int z=0;for(int j=0;j<30;j++)z|=t[y+j];if(z){e.des=1;for(int j=0;j<5;j++)e.pat[j]='0'+t[y+j];e.pat[5]=0;}break;}}
 e.P=lx?p:(lb<0?2:(p^lb));return e;}
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";int nx[12],w[12],d[12];
 for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-')nx[i]=-1;else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 long N=atol(v[1]),MX=atol(v[2]);s=88172645463325252ull^(strtoull(v[3],0,10)*0x9E3779B97F4A7C15ull);
 static long C[2][3][2][3];static char ej[2][3][2][3][80];static char pats[256][24];static long pc[256];static int npat;long alt=0,nov=0;
 for(long n=0;n<N;n++){memset(t,0,L);int p=L/2-1500;int o0=p;
  #define P(S) for(const char*q=S;*q;q++)t[p++]=*q-'0';
  P("10")int k=4+rn(6);for(int i=0;i<k;i++)P("1010");int nl=rn(4);for(int i=0;i<nl;i++){int x=rn(10);P(x<2?"110":x<8?"1010":"1000")}P("1")int h=p;P("010")int nr=1+rn(8);for(int i=0;i<nr;i++){int x=rn(7);P(x==6?"1010":x%3==0?"010":x%3==1?"110":"100")}P("1")
  int q=4,left=o0;E ant={0,2,0,""},desp;int esperando=0;long tov=0;
  for(long i=0;i<MX;i++){int b=t[h],x=q|b;
   if(h<left){left=h;if(i-tov>200){esperando=1;nov++;}tov=i;}
   if(q==4&&!b&&t[h+1]&&!t[h+2]&&t[h-1]&&!t[h-2]){E e=lee(h);
     if(esperando&&i-tov>60){desp=e;int a=ant.des,bp=ant.P,c2=desp.des,dp=desp.P;C[a][bp][c2][dp]++;
       if(!ej[a][bp][c2][dp][0])snprintf(ej[a][bp][c2][dp],80,"%s->%s (n%ld)",a?ant.pat:"-",c2?desp.pat:"-",n);{char key[24];snprintf(key,24,"%s%d>%s%d",a?ant.pat:"al",bp,c2?desp.pat:"al",dp);int j;for(j=0;j<npat;j++)if(!strcmp(pats[j],key))break;if(j==npat&&npat<256)strcpy(pats[npat++],key);if(j<256)pc[j]++;}esperando=0;}
     if(!esperando)ant=e;}
   if(nx[x]<0){alt++;break;}t[h]=w[x];h+=d[x];q=nx[x];if(h<9||h>L-99)break;}}
 printf("desbordamientos %ld, altos %ld\n",nov,alt);for(int j=0;j<npat;j++)printf("PAT %s %ld\n",pats[j],pc[j]);
 const char*S[2]={"alineado","desfase"};
 for(int a=0;a<2;a++)for(int b=0;b<3;b++)for(int c2=0;c2<2;c2++)for(int dd=0;dd<3;dd++)if(C[a][b][c2][dd])
  printf("antes %-8s P%d -> despues %-8s P%d : %6ld   ej %s\n",S[a],b,S[c2],dd,C[a][b][c2][dd],ej[a][b][c2][dd]);}
