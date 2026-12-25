"""Transitorio por filas, criterio estricto. Hojas:
 MOTOR: estado C, cabeza en la palabra del motor (o en la frontera), celda 1 a su izquierda y detras una cadena que se
        pliega entera en filas de tipo 0 (responde Q0 por pchain_n si hay sitio). resto = celdas entre la palabra y el contador sin leer.
 B:     estado B en la frontera, `1 0 0` a la izquierda y detras una cadena que se pliega entera en tipo 0."""
import sys,collections;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from filas import *
TOK={'0':'010','1':'110','2':'100','x':'1010','$':'1'}
PAL=([0,1,0],[1,1,0],[0,0,0],[1,0,0])
def pliegues(W,t):
    """todas las lecturas de W + cola de tipo t como lista de filas; devuelve las de tipo 0 completas (nombres, cerca->lejos)"""
    res=[]
    def rec(W,t,ac):
        if not W:
            if t==0:res.append(ac)
            return
        for n,(c,ty,nx) in ROWS.items():
            cc=cells(c)
            if nx==t and len(W)>=len(cc) and list(W[len(W)-len(cc):])==cc:rec(W[:len(W)-len(cc)],ty,[n]+ac)
    rec(tuple(W),t,[]);return res
def explora(L,R,q,t,fin=False,maxn=6000):
    hojas=[];pend=collections.deque([(tuple(L),tuple(R),q,t,'n','',fin)]);vis={}
    while pend:
        L,R,q,t,m,cam,fin=pend.popleft()
        clave=(L,R,q,t,m,fin)
        if clave in vis:
            hojas.append((cam,'REPETIDO',vis[clave]));continue
        vis[clave]=cam
        if len(vis)>maxn:hojas.append((cam,'TOPE',len(pend)));break
        L=list(L);R=list(R);s=0
        while True:
            Wn=L[::-1]
            if m=='n' and q=='C' and Wn[:1]==[1] and (R[:3] in PAL or (not R and not fin)):
                p=pliegues(Wn[1:],t)
                if p:hojas.append((cam,'MOTOR',('/'.join(p[0]) or '-','t%d'%t,'palabra '+(''.join(map(str,R[:3])) or 'token'),'resto '+(''.join(map(str,R[3:])) or '-')+('$' if fin else ''))));break
            if not R:
                if fin:R=[0];continue
                if m=='n' and q=='B' and Wn[:3]==[0,0,1]:
                    p=pliegues(Wn[3:],t)
                    if p:hojas.append((cam,'B',('/'.join(p[0]) or '-','t%d'%t)));break
                for k,v in TOK.items():pend.append((tuple(L),tuple(cells(v)),q,t,m,cam+' '+k,k=='$'))
                break
            x=T[q,R[0]]
            if x is None:hojas.append((cam,'ALTO',None));break
            R[0]=x[0];q=x[2];s+=1
            if s>20000:hojas.append((cam,'LARGO',None));break
            if x[1]==1:L.append(R.pop(0))
            elif L:R.insert(0,L.pop())
            else:
                r=respuestas(t,m,q)
                if r is not None:
                    for sal,m2 in r:pend.append(((),tuple(R),sal,t,m2,cam+' %s>%s'%(q,sal),fin))
                    break
                if m!='n':hojas.append((cam,'FUERA %s t%d %s'%(m,t,q),None));break
                for n,(c,ty,nx) in ROWS.items():
                    if ty==t:
                        L2=cells(c)[::-1];pend.append((tuple(L2[:-1]),tuple([L2[-1]]+R),q,nx,'n',cam+' [%s]'%n,fin))
                break
    return hojas
def informe(nom,h):
    print('##',nom,dict(collections.Counter(k for _,k,_ in h)))
    vis=set()
    for cam,k,d in h:
        if (k,str(d)) in vis:continue
        vis.add((k,str(d)));print('   %-44s %-9s %s'%(cam[-44:],k,d))
CASOS={'a':([],[1,1,1,0],'A'),'b':([],[1,1,0,0],'A'),'c':([],[1,0,1,0],'D')}
def desde_rotura(f,a,t2):
    """La primera llamada a la cola es la que desborda: D->B sin cambio, C->a, y la cola pasa a ser de tipo t2."""
    L,R,q=CASOS[f];L=list(L);R=list(R)
    while True:
        x=T[q,R[0]];R[0]=x[0];q=x[2]
        if x[1]==1:L.append(R.pop(0))
        elif L:R.insert(0,L.pop())
        elif q=='D':q='B'
        elif q=='C':q=a;break
        else:raise SystemExit('rotura en '+q)
        if not R:raise SystemExit('frontera antes de la rotura')
    return explora([],R,q,t2)
if __name__=='__main__':
    for a,t2 in (('D',3),('F',2),('C',2)):
        for f in 'abc':informe('respuesta %s fase %s'%(a,f),desde_rotura(f,a,t2))
