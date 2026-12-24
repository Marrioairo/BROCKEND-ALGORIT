"""Pruebas de la holgura fina (ver ESPECIFICACION.md). Uso: fina.py REPO CONTEXTOS_DIR FOTOS..."""
import sys,random,gzip,collections
exec(open(__file__.replace('fina.py','densidad.py')).read().split('def fallos')[0])
def h(rs,k,x=2):
    if k<1:return None
    v=2**k-1;m=v
    for r in reversed(rs):
        if r[0]=='t1':
            if v<2:return None
            m=min(m,v);v=(v-x)//3
        else:v=2*v+1
    return v,m
def mal(rs,k,v):
    r=C.casc(rs,k)
    if r is None:return True
    return cap(C.rows_of(r[1]))<(6*v+5 if r[1][0]=='brk' and r[1][1] in 'FC' else v)
def prueba(x,n,s):
    g=random.Random(s);c=collections.Counter()
    for _ in range(n):
        p=g.choice([.1,.3,.5,.6,.8]);k=g.randint(1,12);rs=[('t1',None) if g.random()<p else ('t0',g.random()<.5) for _ in range(g.randint(0,40))]
        a=h(rs,k,x);d=ex(rs,k)
        if x==2 and d and not a:raise SystemExit('FALLO: densa y no fina')
        c['densas']+=d is not None
        if a:c['finas']+=1;c['malas']+=mal(rs,k,a[0])
        elif C.casc(rs,k) is not None:c['no finas con resultado']+=1
        else:c['casc sin resultado']+=1
    return dict(c)
c=prueba(2,150000,7);print('bloque (h-2)/3:',sorted(c.items()));assert not c['malas']
c=prueba(-3,20000,8);print('control negativo (h+3)/3:',sorted(c.items()));assert c['malas']
for f in [CTX+'/contextos.txt.gz',CTX+'/contextos_inicio_real.txt.gz']+sys.argv[3:]:
    n=nf=0;mn=None
    for l in (gzip.open if f.endswith('.gz') else open)(f,'rt'):
        p=l.split()
        if p[0]!='0':continue
        rs,k=chain(p[2]);n+=1;a=h(rs,k)
        if not a:nf+=1;continue
        assert not mal(rs,k,a[0]);b=a[1].bit_length();mn=min(mn,(b,int(p[1]))) if mn else (b,int(p[1]))
    print(f.split('/')[-1],'cadenas',n,'no finas',nf,'min bits de h antes de un bloque',mn)
