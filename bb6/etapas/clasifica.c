// Independent test: random stage-layout events, blank beyond, run cell by cell. Counts halts.
// usage: perturb TABLE START_STATE N MAXSTEPS SEED MINW MAXW MAXITEMS TOPONLY
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L 16384
static uint8_t t[L]; static uint64_t s; static uint32_t rn(uint32_t n){s^=s<<13;s^=s>>7;s^=s<<17;return (uint32_t)((s>>20)%n);}

static int lo(void){int i=0;while(i<L&&!t[i])i++;return i;}
static int ev(int h,int rm,int*d0,int*q0,int*p0,int*ni){ // full-grammar event test
 if(t[h]||t[h-1])return 0;int m=lo();int p=h-2;*d0=9;int first=1;
 for(;;){if(p<m)return 0;int A=t[p],B=t[p-1],C=t[p-2],D=t[p-3];int k;if(A&&p==m){k=4;if(first)*d0=k;break;}
  if(A&&!B&&C&&!D){k=3;p-=4;}else if((A||B)&&!C){k=A?(B?1:2):0;p-=3;}else return 0;if(first)*d0=k;first=0;}
 p=h+1;while(!t[p+1]&&t[p+2]&&!t[p+3]&&!(t[p]&&t[p+1]))p+=4;*ni=0;
 for(;;){if(!(t[p]&&t[p+1]))return 0;p+=2;int q=0,r=0;while(!t[p]&&!t[p+2]&&t[p+3])p+=4,q++;if(!(!t[p]&&t[p+1]))return 0;p+=2;
  while(t[p]&&!t[p+1]&&!t[p+3])p+=4,r++;if(!*ni)*q0=q,*p0=r;++*ni;if(p>rm)return 1;if(t[p]&&!t[p+1]&&t[p+2]&&t[p+3])p+=2;else return 0;}}
static long hist[401];static long ch,nor,kinds;static struct{int a,b,c,d,e;long n;}K[200000];
int main(int c,char**v){int nx[12],w[12],d[12];for(int q=0;q<6;q++)for(int b=0;b<2;b++){char*p=v[1]+q*7+b*3;int i=q*2+b;if(p[0]=='-'){nx[i]=-1;w[i]=d[i]=0;}else{w[i]=p[0]-'0';d[i]=p[1]=='R'?1:-1;nx[i]=(p[2]-'A')*2;}}
 int st=v[2][0]-'A';long N=atol(v[3]);long M=atol(v[4]);s=88172645463325252ull^(strtoull(v[5],0,10)*0x9E3779B97F4A7C15ull);int a=atoi(v[6]),b=atoi(v[7]),mi=atoi(v[8]);
 long exc=0,sinceMax=0,hx[4]={0};long halts=0,edge=0,shown=0;uint64_t tot=0;long mn=1l<<60;
 for(long k=0;k<N;k++){memset(t,0,L);char desc[4096];int o=0;int e=L/2;
  // right: e is 0, then Z,(11 Q 01 P 10)* 11 Q 01 R
  int p=e+1;int zw=rn(3);o+=sprintf(desc+o,"Z=");
  #define W(n,c0,c1,c2,c3) for(int i=0;i<n;i++){int x=rn(2);desc[o++]='0'+x;int q[4]={c0,c1,c2,c3};for(int j=0;j<4;j++)t[p++]=q[j]<0?x:q[j];}
  W(zw,-1,0,1,0)
  int m=1+rn(mi);for(int i=0;i<m;i++){t[p++]=1;t[p++]=1;o+=sprintf(desc+o," Q=");int n=a+rn(b-a+1);W(n,0,-1,0,1);t[p++]=0;t[p++]=1;o+=sprintf(desc+o,",P=");n=a+rn(b-a+1);W(n,1,0,-1,0);if(i<m-1){t[p++]=1;t[p++]=0;}}
  // left: units each beginning at cell e-1 going left: d0=0 0 1(reading leftwards 0,0,1,0->shared) see lenc
  p=e-1;t[p--]=0;int words=1+rn(3);o+=sprintf(desc+o," | L=");
  for(int j=0;j<words;j++){int n=rn(b+2);for(int i=0;i<n;i++){int x=rn(3);desc[o++]='0'+x;int A=x>0,B=x<2;t[p--]=A;t[p--]=B;t[p--]=0;}if(j<words-1){desc[o++]='s';t[p--]=1;t[p--]=0;t[p--]=1;t[p--]=0;}}
  t[p--]=1;desc[o]=0;
  int h=e,q=st*2;long i;int rm=L-1;while(!t[rm])rm--;int out=0;long last=-1;int ec=e,pend=0;int D0=9,Q0=0,P0=0,NI=0;ev(e,rm,&D0,&Q0,&P0,&NI);int nex=0;for(i=0;i<M;i++){int x=q|t[h];if(nx[x]<0){halts++;long g=last<0?-1:i-last;if(g>sinceMax)sinceMax=g;hx[nex>2?3:nex]++;if(i<mn)mn=i;if(shown++<0)printf("  halt step %ld: %s\n",i,desc);break;}t[h]=w[x];if(w[x]){if(h>rm)rm=h;}else if(h==rm){while(rm>0&&!t[rm])rm--;}h+=d[x];q=nx[x];if(h>rm){if(!out){out=1;exc++;nex++;last=i;}}else if(h<ec)out=0;if(out==1&&!pend){pend=1;}if(pend&&q==0&&!t[h]&&i>last){int a,b,c1,d1;if(ev(h,rm,&a,&b,&c1,&d1)){int sh=h-ec;ch++;if(sh>-200&&sh<200)hist[sh+200]++;int kk=0;int f=Q0>4?4:Q0,g=P0>4?4:P0;for(;kk<kinds;kk++)if(K[kk].a==sh&&K[kk].b==D0&&K[kk].c==f&&K[kk].d==g)break;if(kk==kinds&&kinds<200000){K[kinds++]=(typeof(K[0])){sh,D0,f,g,0,0};}K[kk].n++;ec=h;D0=a;Q0=b;P0=c1;NI=d1;pend=0;out=0;}}else if(!pend&&q==0&&!t[h]&&h==ec){int a,b,c1,d1;if((i&15)==0&&ev(h,rm,&a,&b,&c1,&d1)){D0=a;Q0=b;P0=c1;}}if(h<2||h>L-3){edge++;break;}}
  tot+=i;if(pend)nor++;}
 printf("%s w%d-%d items<=%d: runs %ld halts %ld edge %ld steps %.2e minhalt %ld | excursions %ld halts/exc %.1e | halts after 0/1/2/3+ exc %ld %ld %ld %ld | max steps exc->halt %ld\n",v[1],a,b,mi,N,halts,edge,(double)tot,halts?mn:-1,exc,exc?(double)halts/exc:0,hx[0],hx[1],hx[2],hx[3],sinceMax);int ds=0,mi2=999,ma=-999;for(int j=0;j<401;j++)if(hist[j]){ds++;if(j-200<mi2)mi2=j-200;ma=j-200;}printf("   cambios %ld, sin volver aun a la gramatica completa %ld, desplazamientos distintos %d [%d..%d], tipos (despl,d0,|Q0|,|P0|) %ld\n",ch,nor,ds,mi2,ma,kinds);}