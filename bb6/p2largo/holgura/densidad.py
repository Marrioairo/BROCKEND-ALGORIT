"""Pruebas de la holgura por densidad (ver ESPECIFICACION.md).
Uso: python3 -I densidad.py RUTA/busy-beaver-explorer RUTA/contextos"""
import sys,random,gzip
REPO,CTX=sys.argv[1:3]
TR=REPO+'/holdouts/1RB0LD_0LC0RE_1LA0RD_0RB0LD_1RC1RF_1RA---/py/transient';sys.path.insert(0,TR)
import casc as C
src=open(TR+'/refill.py').read();ns={'C':C}
for n in ('chain','cap'):
    i=src.index('def '+n+'(');j=min(x for x in (src.find('\ndef ',i+1),src.find('\nSTEP',i+1),src.find('\nres=',i+1)) if x>0);exec(src[i:j],ns)
chain,cap=ns['chain'],ns['cap']
def ex(rs,k,coste=4):
    """(exponente final, minimo exponente tras un bloque) o None si no es densa"""
    if k<2:return None
    e=k;m=k;detras=None
    for r in reversed(rs):
        if r[0]=='t1':
            if e<coste+2:return None
            e-=coste;m=min(m,e)
        elif detras!='t1':e+=1
        detras=r[0]
    return e,m
def fallos(coste,n,semilla):
    rng=random.Random(semilla);dens=mal=viejas=0
    for _ in range(n):
        p=rng.choice([.15,.3,.45,.6]);k=rng.randint(1,14)
        rs=[('t1',None) if rng.random()<p else ('t0',rng.random()<.5) for _ in range(rng.randint(0,40))]
        x=ex(rs,k,coste);t=sum(r[0]=='t1' for r in rs)
        if coste==4 and 4*t+2<=k and x is None:raise SystemExit('FALLO: su condicion no implica la nueva')
        if x is None:continue
        dens+=1;viejas+=4*t+2<=k
        r=C.casc(rs,k)
        if r is None or cap(C.rows_of(r[1]))<2**x[0]-1:mal+=1
    return dens,viejas,mal
d,v,m=fallos(4,200000,1);print('coste 4: densas %d (de ellas con 4t+2<=k: %d), contraejemplos %d'%(d,v,m));assert m==0
d,v,m=fallos(1,20000,2);print('control negativo, coste 1: densas %d, contraejemplos %d'%(d,m));assert m>0
for f,q in (('contextos_inicio_real.txt.gz','su punto'),('contextos.txt.gz','hub')):
    n=nd=0;old=None;new=None
    for l in gzip.open(CTX+'/'+f,'rt'):
        p=l.split()
        if p[0]!='0':continue
        rs,k=chain(p[2]);t=sum(r[0]=='t1' for r in rs);n+=1;x=ex(rs,k)
        old=min(old,(k-4*t-2,int(p[1]),k,t)) if old else (k-4*t-2,int(p[1]),k,t)
        if x is None:nd+=1;continue
        new=min(new,(x[1]-2,int(p[1]))) if new else (x[1]-2,int(p[1]))
    print('%-8s %d desbordamientos: min k-4t-2 = %d (nuestro %d, k=%d, t=%d); no densas %d; min margen nuevo (ex-2 tras un bloque) = %d (nuestro %d)'%((q,n)+old+(nd,)+new))
    if q=='su punto':assert old[0]==3 and old[2:]==(25,5)
