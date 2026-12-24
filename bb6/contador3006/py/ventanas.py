"""ventanas.py — vecindad de cada defecto en los registros.  uso: python3 ventanas.py registros.txt"""
import re,sys
from collections import Counter
F=re.compile(r'<(\d+)>|S|0|1')
def cl(n): return str(n) if n<=8 else 'B%d'%(n%4)
def run(path,every=1):
    act=Counter(); fro=Counter(); edge=Counter(); n=0
    for l in open(path):
        if not l[0].isdigit(): continue
        n+=1
        st,off,c=l.split(); c=c[:-5]
        t=[int(m.group(1)) if m.group(1) else m.group(0) for m in F.finditer(c)]
        # clusters
        i=0; cls=[]
        while i<len(t):
            if t[i] in ('0','1'):
                j=i
                while j<len(t) and t[j] in ('0','1'): j+=1
                cls.append((i,j)); i=j
            else: i+=1
        for k,(i,j) in enumerate(cls):
            L=t[i-1] if i>=1 else '|'; LL=t[i-2] if i>=2 else '|'
            R=t[j] if j<len(t) else '$'; RR=t[j+1] if j+1<len(t) else '$'
            f=lambda x: cl(x) if isinstance(x,int) else x
            key='%s %s [%s] %s %s'%(f(LL),f(L),''.join(t[i:j]),f(R),f(RR))
            (act if k==len(cls)-1 else fro)[key]+=1
        # left edge pattern
        edge[' '.join((cl(x) if isinstance(x,int) else x) for x in t[:3])]+=1
    return n,act,fro,edge
n,act,fro,edge=run(sys.argv[1])
print('registros',n)
print('== activo (cumulo mas a la derecha)',len(act))
for k,v in sorted(act.items(),key=lambda kv:-kv[1]): print('%8d %s'%(v,k))
print('== congelados',len(fro))
for k,v in sorted(fro.items(),key=lambda kv:-kv[1]): print('%8d %s'%(v,k))
print('== borde izquierdo')
for k,v in edge.most_common(30): print('%8d %s'%(v,k))
