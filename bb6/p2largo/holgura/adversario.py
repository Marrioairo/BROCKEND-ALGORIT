"""Cadena de pasos del adversario. Uso: python3 adversario.py DIR_BLOCKJUMP ELIGE DUMPP FOTO I0 EPOCAS M SEMILLA OBJ
(DIR_BLOCKJUMP: copia de su py/blockjump con contextos/run_pre.patch aplicado; FOTO: contextos.txt.gz)."""
import sys,io,gzip,subprocess,statistics,tempfile,os
BJ,ELIGE,DUMPP,FOTO,I0,EP,M,SEM=sys.argv[1:9];OBJ=sys.argv[9];sys.path.insert(0,BJ);os.chdir(BJ)
import run_pre as R
I0,EP,M,SEM=int(I0),int(EP),int(M),int(SEM)
ctx={}
for l in gzip.open(FOTO,'rt'):
    p=l.split()
    if p[0]=='0':ctx[int(p[1])]=(p[2],p[3])
def salta(tl):
    """de una linea T a la foto del desbordamiento siguiente"""
    tp=R.load(tl);lo0=R.norm(tp)[0];out=io.StringIO()
    R.main(1e300,None,start=tl,out=out,stop=lambda tape,st:R.norm(tape)[0]<lo0)
    ps=[l for l in out.getvalue().split('\n') if l.startswith('P ') and int(l.split()[2])==lo0]
    if 'HALT' in out.getvalue():return 'HALT'
    if not ps:return None
    r=subprocess.run([DUMPP],input=ps[-1]+'\n',capture_output=True,text=True).stdout.split()
    return (r[2],r[3]) if r and r[0]=='0' else None
foto=ctx[I0];ok=0
for n in range(EP):
    r=subprocess.run([ELIGE,str(M),str(SEM*1000+n),'30','300000',OBJ],input=' '.join(foto)+'\n',capture_output=True,text=True).stdout.strip().split('\n')
    v=[tuple(map(int,l.split()[1:])) for l in r if l.startswith('VAR')];alto=r.count('ALTO');il=r.count('ILEG')
    if not v:print(n,'sin variantes','altos',alto,'ilegibles',il);break
    b=min(v);print('%3d obj=%d phi=%.1f min_phi_j=%.1f k=%d t=%d d=%d | phi mediana=%.1f max=%.1f altos=%d ileg=%d de %d'%((n,b[0],b[1]/1000,b[2]/1000)+b[3:]+(statistics.median(x[1] for x in v)/1000,max(x[1] for x in v)/1000,alto,il,max(M,1))),flush=True)
    foto=salta(r[-1])
    if os.environ.get('FOTOS') and isinstance(foto,tuple):open(os.environ['FOTOS'],'a').write('0 %d %s %s\n'%(n+1,foto[0],foto[1]))
    if foto is None or foto=='HALT':print('fin:',foto);break
    if M==0:
        igual=foto==ctx.get(I0+n+1);ok+=igual;print('    igual al contexto real %d: %s'%(I0+n+1,igual))
