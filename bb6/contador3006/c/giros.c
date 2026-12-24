#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* giros K V Y : todos los contextos de K bloques 0..V, separadores S01, d=0/1; cuenta estados de salida, imprime HALT */
static const char*TAB="1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---";
int main(int c,char**v){int K=atoi(v[1]),V=atoi(v[2]),Y=atoi(v[3]);long cnt[8]={0},tot=0;static char T[4096];
 long nv=1,ns=1;for(int i=0;i<K;i++)nv*=V+1;for(int i=1;i<K;i++)ns*=3;
 for(long e=0;e<nv;e++)for(long f=0;f<ns;f++)for(int d=0;d<2;d++){int n[16];char s[16];long a=e;for(int i=0;i<K;i++){n[i]=a%(V+1);a/=V+1;}a=f;for(int i=1;i<K;i++){s[i]="S01"[a%3];a/=3;}
  memset(T,0,1024);int p=300;for(int i=0;i<K;i++){if(i){if(s[i]=='S'){T[p+1]=T[p+2]=1;p+=5;}else T[p++]=s[i]-'0';}for(int k=0;k<n[i];k++){T[p]=1;p+=2;}}
  T[p++]=d;int h=p;T[p++]=1;for(int k=0;k<Y;k++){T[p]=1;p+=2;}T[p++]=1;int end=p,q=0,r=7;
  for(int t=0;t<20000;t++){if(h==end){r=q;break;}const char*g=TAB+7*q+3*T[h];if(*g=='-'){r=6;break;}T[h]=*g-'0';h+=g[1]=='R'?1:-1;q=g[2]-'A';if(h<2)break;}
  cnt[r]++;tot++;if(r==6||r==7){if(cnt[r]<=40){printf("%s ",r==6?"HALT":"?");for(int i=0;i<K;i++){if(i)printf("%c ",s[i]);printf("%d ",n[i]);}printf("| d=%d\n",d);}}}
 printf("K%d V%d Y%d tot %ld  A%ld B%ld C%ld D%ld E%ld F%ld HALT%ld ?%ld\n",K,V,Y,tot,cnt[0],cnt[1],cnt[2],cnt[3],cnt[4],cnt[5],cnt[6],cnt[7]);}
