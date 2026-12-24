/* Localidad del transitorio. Desde una linea P: simular hasta el desbordamiento (se mueve el extremo izquierdo).
   En ese momento, cambiar al azar los tokens del contador derecho (desde el motor E0 = celda con mas visitas en C
   antes del desbordamiento) a partir del token J; simular W pasos mas; leer la estructura de la cadena (de la celda
   izquierda hasta 2 antes del motor nuevo, filas 1000/1010 -> d, 110 -> T). Imprime i J iguales/variantes. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L (1<<17)
static uint8_t t[L],t0[L],tov[L];static char line[1<<17];static long vc[L];static int nx[12],w[12],d[12];
static uint64_t s=88172645463325252ull;static uint32_t rn(uint32_t n){s^=s<<13;s^=s>>7;s^=s<<17;return (uint32_t)((s>>20)%n);}
static int H,Q,LEFT;static uint8_t snap[L];static int SNAPE=-1;static long ultima=-1;
static long run(long n,int*left,int count){for(long i=0;i<n;i++){int b=t[H],x=Q|b;if(H<*left){*left=H;if(count<0)return i;}
  if(count>0&&Q==4){vc[H]++;if(H==SNAPE&&t[H-1]){memcpy(snap,t,L);ultima=i;}}if(nx[x]<0)return -1;t[H]=w[x];H+=d[x];Q=nx[x];}return n;}
static void estructura(int left,char*out,int e){uint8_t*t=snap;
  int y=left;while(!t[y])y++;int k=0;y+=2;while(y<=e-2){if(t[y]&&!t[y+1]&&t[y+2]&&!t[y+3]&&y+3<=e-2){out[k++]='d';y+=4;}
   else if(t[y]&&!t[y+1]&&!t[y+2]&&!t[y+3]&&y+3<=e-2){out[k++]='d';y+=4;}else if(t[y]&&t[y+1]&&!t[y+2]&&y+2<=e-2){out[k++]='T';y+=3;}else{out[k++]='?';break;}}
  sprintf(out+k," e=%d",e);}
static void medir(uint8_t*base,int h0,int q0,int left,long W,char*out){
  int lf=left;memcpy(t,base,L);H=h0;Q=q0;memset(vc,0,sizeof vc);SNAPE=-1;if(run(W/2,&lf,0)<0){strcpy(out,"ALTO");return;}run(W/2,&lf,1);
  int e=0;long bv=-1;for(int y=0;y<L;y++)if(vc[y]>bv){bv=vc[y];e=y;}
  lf=left;memcpy(t,base,L);H=h0;Q=q0;memset(vc,0,sizeof vc);SNAPE=e;ultima=-1;run(W/2,&lf,0);run(W/2,&lf,1);
  if(ultima<0){strcpy(out,"SINFOTO");return;}estructura(lf,out,e);}
int main(int c,char**v){const char*M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---";
 for(int i=0;i<12;i++){const char*p=M+3*i;if(p[0]=='-')nx[i]=-1;else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 long W=atol(v[1]);int NV=atoi(v[2]);int I0=atoi(v[3]),I1=atoi(v[4]);
 while(fgets(line,sizeof line,stdin)){if(line[0]!='P'||line[1]!=' ')continue;char st,cells[1<<16];long lo,pos,e1,hub;char tstr[400];
  if(sscanf(line,"P %399s %ld %ld %c %ld %65535s %ld",tstr,&lo,&pos,&st,&e1,cells,&hub)!=7)continue;
  if(-lo/2<I0||-lo/2>I1)continue;
  memset(t,0,L);memset(vc,0,sizeof vc);long off=L/2-lo-30000;int n=strlen(cells);for(int i=0;i<n;i++)t[lo+off+i]=cells[i]-'0';
  H=pos+off;Q=(st-'A')*2;int left=lo+off;while(!t[left])left++;
  /* hasta el desbordamiento, contando visitas en C */
  {int l2=left;for(long i=0;i<400000000L;i++){int b=t[H],x=Q|b;if(H<l2)break;if(Q==4)vc[H]++;t[H]=w[x];H+=d[x];Q=nx[x];}}
  int e0=0;long bv=-1;for(int y=0;y<L;y++)if(vc[y]>bv){bv=vc[y];e0=y;}
  memcpy(tov,t,L);int Hov=H,Qov=Q;
  /* tokens del contador derecho desde e0+3 */
  int tp[4096],nt=0;{int z=e0+3;while(nt<4000){tp[nt]=z;if(!t[z]&&t[z+1]&&!t[z+2])z+=3;else if(t[z]&&t[z+1]&&!t[z+2])z+=3;else if(t[z]&&!t[z+1]&&t[z+2]&&!t[z+3])z+=4;else if(t[z]&&!t[z+1]&&!t[z+2]){int q=0;for(int j=1;j<12;j++)q|=t[z+j];if(!q)break;z+=3;}else break;nt++;}tp[nt]=z;}
  char ref[8192];medir(tov,Hov,Qov,left-2,W,ref);
  printf("i=%ld tokens=%d ref=%s\n",-lo/2,nt,ref);
  int Js[]={1,2,3,4,6,8,12,16,24,32,48,64};
  for(int jj=0;jj<12;jj++){int J=Js[jj];if(J>=nt)break;int same=0;
   for(int vv=0;vv<NV;vv++){memcpy(t,tov,L);
    /* reescribir tokens J..nt-1 al azar, conservando la longitud total no es posible; se reescribe la cola entera */
    int z=tp[J];for(int y=z;y<tp[nt]+2;y++)t[y]=0;int m=nt-J;
    for(int q=0;q<m;q++){int r=rn(8);const char*wd=r<3?"010":r==3?"1010":r<6?"110":"100";for(const char*c2=wd;*c2;c2++)t[z++]=*c2-'0';}
    t[z]=1;
    char o[8192];static uint8_t var[L];memcpy(var,t,L);medir(var,Hov,Qov,left-2,W,o);
    same+=!strcmp(o,ref);}
   printf("  J=%d iguales %d/%d\n",J,same,NV);}
  fflush(stdout);}
}
