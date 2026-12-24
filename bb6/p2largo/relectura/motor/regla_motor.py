"""Regla del extremo del motor (observada, no demostrada). Proyecto de MAR (TecNM), con Claude.

Uso: python3 -I regla_motor.py RUTA_A/busy-beaver-explorer volcado1.txt [volcado2.txt ...]

Cada volcado (de dump.c o dump3.c) tiene una linea por desbordamiento: "run i pre right", con la cinta en el ultimo
inicio del motor antes del desbordamiento (pre = celdas desde el primer 1 hasta B-2, right = desde la palabra B).
Para cada par de desbordamientos consecutivos se predice la cadena siguiente con las funciones del otro equipo
(casc + llenado hasta la capacidad + relectura: py/transient/casc.py y refill.py, commit 050be45, solo lectura) y se
compara con la cadena real del siguiente desbordamiento, palabra a palabra desde el extremo lejano.

Regla que se comprueba: la cadena real es la predicha seguida de d digitos 1 en el extremo del motor, con
  d = 2 + j  si el primer token del contador tras la palabra es un digito 0 o 1 seguido de j bloques x2,
  d = 1      si es un digito 2 o un bloque x2.

Volcados guardados en volcados/ (las semillas de dump3 no quedaron fijadas, por eso se guardan los volcados):
  d0: ./dump 3000000000 0 0 1                       (desde la cinta en blanco)
  d1-d3: ./dump 3000000 1 SEMILLA 300               (semillas 1, 2, 3; cadenas al azar)
  e1-e4: dump2 (cadenas con bloques al azar; k minimo 10, 12, 14, 9)
  f1-f4: ./dump3 400000000 1 SEMILLA 1 K PALABRA     (palabras reales 0T10T0T11, 01T11, 0T1T111110, 0T1110T11, K = 4t+2)
"""
import sys,collections,gzip
REPO=sys.argv[1]
TR=REPO+'/holdouts/1RB0LD_0LC0RE_1LA0RD_0RB0LD_1RC1RF_1RA---/py/transient'
sys.path.insert(0,TR)
import casc as C
src=open(TR+'/refill.py').read()
ns={'C':C,'collections':collections}
for name in ('chain','cap','rr'):
    i=src.index('def '+name+'(')
    end=min(x for x in (src.find('\ndef ',i+1),src.find('\nres=',i+1)) if x>0)
    exec(src[i:end],ns)
chain,cap,rr=ns['chain'],ns['cap'],ns['rr']
def toks(r):
    out=[];i=3
    while i<len(r):
        for w,n in (('010','0'),('110','1'),('100','2'),('1010','x')):
            if r.startswith(w,i):out.append(n);i+=len(w);break
        else:break
    return out
def palabras(pre):
    ch=chain(pre)
    if not ch:return None
    rs,k=ch
    return '1'*k+''.join('T' if r[0]=='t1' else ('1' if r[1] else '0') for r in reversed(rs))
data=collections.defaultdict(list)
for f in sys.argv[2:]:
    for l in (gzip.open(f,'rt') if f.endswith('.gz') else open(f)):
        p=l.split()
        if len(p)==4:data[(f,p[0])].append((int(p[1]),p[2],p[3]))
tab=collections.defaultdict(collections.Counter);cuenta=collections.Counter()
for key in sorted(data):
    lst=data[key]
    for a,b in zip(lst,lst[1:]):
        if b[0]!=a[0]+1:continue
        ch=chain(a[1])
        if not ch:cuenta['cadena previa no se lee']+=1;continue
        res=C.casc(*ch)
        if not res:cuenta['casc sin resultado']+=1;continue
        m,o=res;kind=o[0]+(o[1] if o[0]=='brk' else '')
        rows=C.rows_of(o);full=C.pabsorb(rows,cap(rows))
        if full is None:cuenta['sin capacidad']+=1;continue
        wp=''.join(rr(full)[0]);pr=palabras(b[1])
        if pr is None:cuenta['cadena siguiente no se lee']+=1;continue
        cuenta['bloques en la prediccion' if 'T' in wp else 'sin bloques en la prediccion']+=1
        cuenta['tipo '+kind]+=1
        if not pr.startswith(wp):cuenta['la prediccion no es prefijo']+=1;continue
        tk=toks(a[2]);first=tk[0] if tk else '-';j=0
        while 1+j<len(tk) and tk[1+j]=='x':j+=1
        d=2+j if first in '01' else 1
        extra=pr[len(wp):]
        tab[(a[2][:3],first)]['cumple' if (len(extra)==d and set(extra)<={'1'}) else 'NO cumple']+=1
for k,v in sorted(cuenta.items()):print('%6d  %s'%(v,k))
print('palabra del motor, primer token: resultado')
for k in sorted(tab):print('  ',k,dict(tab[k]))
