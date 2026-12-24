import collections,sys
W={}
for l in open('/tmp/claude-0/s/932396726795/scratchpad/bj/misc.txt'):
    p=l.split()
    if p[1]=='NOPARSE':continue
    W[int(p[0])]=('1'*int(p[1]))+(p[2] if p[2]!='|' else '')
def pos(w):
    # distancia (en filas de digito) de cada T al extremo del motor
    out=[];d=0
    for ch in reversed(w):
        if ch=='T':out.append(d)
        else:d+=1
    return out,d  # d = filas totales
c=collections.Counter();ej=collections.defaultdict(list)
for i in sorted(W):
    if i+1 not in W:continue
    a,na=pos(W[i]);b,nb=pos(W[i+1])
    sa=collections.Counter(a);sb=collections.Counter(b)
    perdidos=sorted((sa-sb).elements());nuevos=sorted((sb-sa).elements())
    E=int(sys.argv[1]) if len(sys.argv)>1 else 6
    cerca_n=[x for x in nuevos if x<E];lejos_n=[x for x in nuevos if x>=E]
    cerca_p=[x for x in perdidos if x<E];lejos_p=[x for x in perdidos if x>=E]
    clave=('filas %+d'%(nb-na), 'lejos: -%d +%d'%(len(lejos_p),len(lejos_n)))
    c[clave]+=1;ej[clave].append((i,lejos_p,lejos_n,cerca_p,cerca_n))
for k,v in sorted(c.items(),key=lambda x:-x[1]):print(v,k, ej[k][:3])
