"""Cierre finito del transitorio. Nodo B(L): cinta izq = L ++ 100, cabeza entra en B en digitos alineados; L = cadena Q0 abstracta.
Oraculo Q0 (izq): D->B sin cambio; C->E (+1) o C->B seguido obligatoriamente de C->E (+1). n = llamadas aceptadas por L."""
import collections
from simb2 import T,TOK,FASES,lee_der
def filas(s):
    """lee filas de izquierda a derecha; devuelve (filas, cola)"""
    f=''
    while True:
        if s[:3]=='110':f+='T';s=s[3:]
        elif s[:4]in('1000','1010'):f+=s[2];s=s[4:]
        else:return f,s
def paso(t,h,q,prot,mid,n,modo,maxs=2000):
    """modo: 'Q0' tras nodo B. Devuelve lista de resultados terminales o de frontera."""
    t=dict(t);vuelta=False
    for s in range(maxs):
        R=max(t)
        if h>R:return [('FR',q,t,prot,mid,n)]
        if h<0:
            if mid:
                if q!='C':return [('PROT',q,mid,t,n)]
                q='E';n+=1;mid=0
            elif q=='D':q='B'
            elif q=='C':
                a=dict(t);return sum([paso(a,0,'E',prot,0,n+1,modo),paso(a,0,'B',prot,1,n,modo)],[])
            else:return [('PROT',q,mid,t,n)]
            h=0;continue
        izq=''.join(str(t[i]) for i in range(0,h));der=''.join(str(t[i]) for i in range(h,R+1))
        if q=='C' and der[:3]=='010' and not mid:
            f,c=filas(izq)
            if c=='1':return [('MOTOR',f,n)+lee_der(der[3:])]
        x=T[q,t[h]]
        if x is None:return [('ALTO',q,mid,t,n)]
        t[h]=x[0];h+=x[1];q=x[2]
    return [('LARGO',q,mid,t,n)]
def cinta(s):return {i:int(c) for i,c in enumerate(s)}
if __name__=='__main__':
    pend=[('B','100',0,'B')];vis=set();res=[]
    while pend:
        q,s,mid,cam=pend.pop(0)
        f,c=filas(s)
        if q=='B' and c=='100' and not mid:
            if f:print('  %-14s -> B(L%s)'%(cam,f))
            if 'B' in vis:continue
            vis.add('B')
        elif (q,s,mid) in vis:continue
        else:vis.add((q,s,mid));print('  %-14s nodo %s|%s mid%d'%(cam,s,q,mid))
        if len(vis)>60:print('NO CIERRA');break
        t=cinta(s);R=len(s)-1
        ops=[(cam+' r'+a,t,R,a) for a in 'AD'] if q=='C' else []
        if q!='C':
            for k,v in TOK.items():
                t2=dict(t)
                for i,ch in enumerate(v+('000000' if k=='$' else '')):t2[R+1+i]=int(ch)
                ops.append((cam+' '+k,t2,R+1,q))
        for cm,t2,h,qq in ops:
            for r in paso(t2,h,qq,None,mid,0,'Q0'):
                if r[0]=='FR':
                    if r[5]:print('  !! llamadas previas',cm,r[5])
                    pend.append((r[1],''.join(str(r[2][i]) for i in sorted(r[2])),r[4],cm))
                else:res.append((cm,r))
    print('nodos',len(vis),'hojas',len(res))
    for cm,r in res:
        if r[0]=='MOTOR':print('  %-14s MOTOR filas L+%-3s llam %d digitos %-3s resto %s'%(cm,r[1],r[2],r[3] or '-',r[4] or 'ok'))
        else:print('  !!',cm,r)
