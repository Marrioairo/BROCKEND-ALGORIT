/* Lee lineas P (paso, celda izquierda, cabeza, estado, E1, celdas, hub) de run_pre.py: la cinta MBACK llamadas al
   hub antes del final de un salto (el salto termina junto al desbordamiento). Simula hasta que el extremo izquierdo
   se mueve. El motor es la celda con mas visitas en estado C en ese tramo; se toma la cinta en la ultima visita en C
   a esa celda con un 1 a su izquierda. Imprime "0 i pre right" (formato de dump.c), i = -(celda izquierda)/2. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L (1<<17)
static uint8_t t[L],t0[L];static char buf[1<<17];static char line[1<<17];static long vc[L];
static int nx[12],w[12],d[12];
static long sim(int h,int q,int left,int*hi,int eng,int snap){long i;
  for(i=0;i<400000000L;i++){int b=t[h],x=q|b;if(h>*hi)*hi=h;
   if(h<left)return i;
   if(q==4){vc[h]++;
    if(snap&&h==eng&&t[h-1]){int l2=left;while(!t[l2])l2++;int e=*hi+2;while(e>h&&!t[e])e--;int k=0;
      for(int y=l2;y<=h-2;y++)buf[k++]='0'+t[y];buf[k++]=' ';for(int y=h;y<=e;y++)buf[k++]='0'+t[y];buf[k]=0;}}
   if(nx[x]<0)return -1;t[h]=w[x];h+=d[x];q=nx[x];}
  return -2;}
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";
 for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-')nx[i]=-1;else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 while(fgets(line,sizeof line,stdin)){if(line[0]!='P'||line[1]!=' ')continue;char st,cells[1<<16];long lo,pos,e1,hub;char tstr[400];
  if(sscanf(line,"P %399s %ld %ld %c %ld %65535s %ld",tstr,&lo,&pos,&st,&e1,cells,&hub)!=7)continue;
  memset(t0,0,L);long off=L/2-lo-30000;int n=strlen(cells);for(int i=0;i<n;i++)t0[lo+off+i]=cells[i]-'0';
  int left=lo+off;while(!t0[left])left++;
  memcpy(t,t0,L);memset(vc,0,sizeof vc);int hi=lo+off+n;long r=sim(pos+off,(st-'A')*2,left,&hi,-1,0);
  if(r<0){printf("FALLO %ld %ld\n",-lo/2,r);continue;}
  int e=0;long bv=-1;for(int y=0;y<L;y++)if(vc[y]>bv){bv=vc[y];e=y;}
  memcpy(t,t0,L);buf[0]=0;hi=lo+off+n;sim(pos+off,(st-'A')*2,left,&hi,e,1);
  fprintf(stderr,"i=%ld pasos=%ld motor=%ld visitas=%ld hub=%ld\n",-lo/2,r,e-off,bv,hub);
  if(buf[0])printf("0 %ld %s\n",-lo/2,buf);else printf("SIN %ld\n",-lo/2);fflush(stdout);}
}
