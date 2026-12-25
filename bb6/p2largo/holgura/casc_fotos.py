"""casc del otro equipo sobre las cadenas de unas fotos "0 i pre right". Uso: casc_fotos.py REPO ARCHIVO..."""
import sys,gzip
sys.argv.insert(2,'/dev/null');exec(open(__file__.replace('casc_fotos.py','densidad.py')).read().split('def fallos')[0])
for f in sys.argv[3:]:
    op=gzip.open if f.endswith('.gz') else open;n=mal=0
    for l in op(f,'rt'):
        p=l.split()
        if p[0]!='0':continue
        c=chain(p[2])
        if not c:print('  ilegible',p[1]);continue
        rs,k=c;n+=1;r=C.casc(rs,k);x=ex(rs,k);t=sum(q[0]=='t1' for q in rs)
        if r is None:mal+=1
        if not f.endswith('.gz'):print('  foto %s: k=%d t=%d densa=%s casc=%s'%(p[1],k,t,x is not None,'NINGUNO' if r is None else r[1][0] if isinstance(r[1],tuple) else type(r[1]).__name__))
    print(f.split('/')[-1],': fotos',n,'casc sin resultado',mal)
