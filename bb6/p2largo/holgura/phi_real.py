"""phi = digitos - log2(3)*bloques en los desbordamientos reales consecutivos. Uso: phi_real.py CONTEXTOS..."""
import sys,gzip,re,math
L=math.log2(3)
def cuenta(pre):
    i=2;d=t=0
    while i<len(pre):
        if pre.startswith(('1000','1010'),i):d+=1;i+=4
        elif pre.startswith('110',i):t+=1;i+=3
        else:return None
    return d,t
assert cuenta('10'+'1010'*3+'110'+'1000')==(4,1) and cuenta('1011')is None
for f in sys.argv[1:]:
    v={}
    for l in gzip.open(f,'rt'):
        p=l.split()
        if p[0]=='0' and cuenta(p[2]):v[int(p[1])]=cuenta(p[2])
    ph={i:d-L*t for i,(d,t) in v.items()};D=[(ph[i+1]-ph[i],i) for i in sorted(ph) if i+1 in ph]
    n=[x for x in D if x[0]<-1e-9]
    print('%s: %d pares; phi baja en %d; peor %.2f (de %d al siguiente); subida media %.2f'%(f.split('/')[-1],len(D),len(n),*min(D),sum(x[0] for x in D)/len(D)))
    print('  bajadas mayores:',[(i,round(x,2),v[i],v[i+1]) for x,i in sorted(n)[:6]])
