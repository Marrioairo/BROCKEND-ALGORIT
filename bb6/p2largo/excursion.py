T={}
M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---"
for i in range(12):
    p=M[3*i:3*i+3];T[i//2,i%2]=None if p=='---' else (int(p[0]),1 if p[1]=='R' else -1,'ABCDEF'.index(p[2]))
pos=[l.split()[1] for l in open('pl.txt')]
import itertools,collections
def exc(w):
    t=collections.defaultdict(int)
    for i,c in enumerate(w):t[i]=int(c)
    n=len(w);t[n]=0;t[n+1]=t[n+2]=1;h=n;q=2;mn=n
    for k in range(100000):
        x=T[q,t[h]]
        if x is None:return 'HALT',mn
        t[h]=x[0];h+=x[1];q=x[2];mn=min(mn,h)
        if h==n and k>3 and q!=2 or h>n:
            return 'ABCDEF'[q],mn
        if h==n and k>8: return 'C',mn
    return '?',mn
c=collections.Counter();ro=collections.Counter()
for w in pos:
    r,m=exc(w);c[r]+=1
    if m<0: ro[(r,m,w)]+=1
print('salidas en positivos',c);print('acarreo pasa del extremo:',len(ro))
for (r,m,w),_ in sorted(ro.items(),key=lambda x:len(x[0][2]))[:40]:print(r,m,w)
# all bad words
ps=set(pos);bad=[];good=0;L=17
for n in range(0,L-4):
    for u in itertools.product('01',repeat=n):
        if n and u[0]=='0':continue
        w=''.join(u)+'1101';r,m=exc(w)
        if r!='C':bad.append(w)
        else:good+=1
print('todas las palabras hasta',L,': malas',len(bad),'buenas',good,'positivos cortos',sum(len(w)<=L for w in ps),'interseccion',len(ps&set(bad)))
print([b for b in bad if len(b)<13][:60])
print(sorted([p for p in ps if len(p)<=17],key=len)[:80])
