"""Grafo de fronteras: nodo = (estado q al salir por la derecha, cinta local izquierda completa). Arista = digito revelado."""
import collections,sys
from simb2 import T,TOK,FASES,lee_izq,lee_der,paridad
def avanza(t,h,q,p,roto,resp,maxs=3000):
    """corre hasta frontera derecha, MOTOR o caso especial. Devuelve lista de (tipo,datos)"""
    t=dict(t);n=0;lomin=h
    for s in range(maxs):
        lo,R=min(t),max(t);lomin=min(lomin,h)
        if h>R:return [('FR',q,t,p,roto,lomin-lo)]
        if h<lo:
            if not roto:
                if q=='D':q='B'
                elif q=='C':q=resp;roto=1
                else:return [('PROT',q,t,p,roto,0)]
            elif p=='Q0d' and q=='D':q='B'
            elif p=='Q0d' and q=='C':q='D'
            elif p=='Q2' and q in'AD':q='C'
            elif p=='Q0d' and q=='A':
                o=[]
                for cel,p2 in(('0100','Q0d'),('0101','Q0d'),('0101','Q2')):
                    t2=dict(t)
                    for i,c in enumerate(cel):t2[lo-1-i]=int(c)
                    o+=avanza(t2,h,q,p2,roto,resp)
                return o
            else:return [('PROT',q,t,p,roto,0)]
            h=lo;continue
        if roto and q=='C' and t[h]==0 and t.get(h+1)==1 and t.get(h+2)==0:
            f=lee_izq(p,''.join(str(t[i]) for i in range(lo,h)))
            if f:
                z,r=lee_der(''.join(str(t[i]) for i in range(h+3,R+1)));return [('MOTOR',f,z,r,paridad(f,z),p)]
        x=T[q,t[h]]
        if x is None:return [('ALTO',q,t,p,roto,0)]
        t[h]=x[0];h+=x[1];q=x[2]
    return [('LARGO',q,t,p,roto,0)]
def norm(t):
    lo=min(t);return tuple(t[i] for i in range(lo,max(t)+1))
if __name__=='__main__':
    prof=int(sys.argv[1]);hoj=collections.Counter();mal=[]
    for resp in 'DFC':
        for f,(q0,w) in FASES.items():
            t={0:1,1:int(w[0]),2:int(w[1]),3:int(w[2])}
            capa=avanza(t,0,q0,{'D':'Q0d','F':'Q2','C':'Q2'}[resp],0,resp);print('##',resp,f)
            vis=set()
            for d in range(prof):
                sig=[]
                for r in capa:
                    if r[0]=='MOTOR':hoj[r[3] or 'ok',r[4]]+=1;continue
                    if r[0]!='FR':mal.append((resp,f,d,r));continue
                    _,q,t,p,ro,al=r;k=(q,norm(t),p)
                    if k in vis:continue
                    vis.add(k)
                    if d<=3:print('  d%d %s %-26s %s alcance %d'%(d,q,''.join(map(str,k[1])),p if ro else 'antes',al))
                    R=max(t)
                    if q=='C':
                        for a in 'AD':sig+=avanza(t,R,a,p,ro,resp)
                    else:
                        for v in list(TOK.values())[:4]:
                            t2=dict(t)
                            for i,c in enumerate(v):t2[R+1+i]=int(c)
                            sig+=avanza(t2,R+1,q,p,ro,resp)
                capa=sig
    print(hoj);print(len(mal),collections.Counter((m[0],m[1],m[3][0]) for m in mal))
