/* Desde la cinta en blanco: en cada desbordamiento (la cabeza pasa por primera vez a la izquierda del extremo, tras >200 pasos
   sin hacerlo) anota k (digitos 1 del tramo alto), llamadas derechas desde el desbordamiento anterior (la cabeza cruza
   de hw+2 a hw+3, con hw la palabra del motor) y las 4 celdas tras la palabra. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L (1<<22)
static uint8_t t[L];
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";int nx[12],w[12],d[12];
 for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-')nx[i]=-1;else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 long MX=atol(v[1]);int h=L/2,q=0,left=h,hw=-1;long tov=-1000,rc=0,nov=0,minrc=1L<<60;static long porK[64];static long minK[64];for(int i=0;i<64;i++)minK[i]=1L<<60;
 for(long i=0;i<MX;i++){int b=t[h],x=q|b;
  if(h<left){left=h;if(i-tov>200){nov++;int y=left;while(!t[y])y++;int k=0;y+=2;while(t[y]&&!t[y+1]&&t[y+2]&&!t[y+3]){k++;y+=4;}
     if(nov>1&&k<64){porK[k]++;if(rc<minK[k])minK[k]=rc;}
     if(nov<=12||nov%50==0)printf("desb %ld paso %ld k=%d llamadas_der_desde_el_anterior=%ld tras_palabra=%d%d%d%d\n",nov,i,k,rc,hw>0?t[hw+3]:9,hw>0?t[hw+4]:9,hw>0?t[hw+5]:9,hw>0?t[hw+6]:9);rc=0;}tov=i;}
  if(q==4&&!b&&t[h+1]&&!t[h+2]&&t[h-1]&&!t[h-2])hw=h;
  int h0=h;
  if(nx[x]<0){printf("ALTO en el paso %ld\n",i);return 0;}t[h]=w[x];h+=d[x];q=nx[x];
  if(hw>0&&h0==hw+2&&h==hw+3)rc++;
  if(h<9||h>L-9){printf("cinta agotada paso %ld\n",i);break;}}
 printf("desbordamientos %ld en %ld pasos\n",nov,MX);for(int k=0;k<64;k++)if(porK[k])printf("k=%d: %ld desbordamientos, minimo de llamadas derechas desde el anterior %ld\n",k,porK[k],minK[k]);}
