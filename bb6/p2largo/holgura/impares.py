"""casc en las ventanas impares. Uso: impares.py REPO ARCHIVO..."""
import sys,collections
A=sys.argv[2:];sys.argv=[sys.argv[0],sys.argv[1],'/dev/null'];exec(open(__file__.replace('impares.py','densidad.py')).read().split('def fallos')[0])
c=collections.Counter();mm=collections.Counter();il=0;bits=collections.Counter();ej={}
for f in A:
    for l in open(f):
        if not l.startswith('W'):
            print(l.strip());continue
        w=l.split()[2]
        if not w.endswith('1101'):il+=1;continue
        q=chain(w[:-4])
        if not q:il+=1;continue
        rs,k=q
        # si la cadena no tiene filas mas alla de la racha, chain ya la mete en k
        r=C.casc(rs,k)
        if r is None:c['sin resultado']+=1;continue
        m,o=r;a=o[1] if o[0]=='brk' else 'abs';c[a]+=1;mm[(a,min(m,9))]+=1;bits[m.bit_length()]+=1
        if a=='D' and m<4:ej.setdefault((a,m),(k,w))
print('ilegibles',il,'respuestas',dict(c));print('m pequeno (9 = 9 o mas):',sorted(mm.items()));print('bits de m:',sorted(bits.items()));print('ejemplos',ej)
