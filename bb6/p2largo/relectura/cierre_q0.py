"""Cierre del frente bajo el protocolo Q0: conjunto de (W, t) que responden Q0 y cuyos sucesores siguen en el conjunto."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from filas import *
def pliega(W,t):
    W=list(W);cambio=True
    while cambio:
        cambio=False
        for n,(c,ty,nx) in ROWS.items():
            cc=cells(c)
            if nx==t and len(W)>=len(cc) and W[len(W)-len(cc):]==cc:
                W=W[:len(W)-len(cc)];t=ty;cambio=True;break
    return tuple(W),t
def q0(W,t):
    """Devuelve (ok, razon, sucesores)"""
    try:
        d=llama(list(W),t,'n','D')
    except Fuera as e:return False,'D: '+str(e),[]
    for q,W2,t2,m2 in d:
        if q!='B' or m2!='n' or pliega(W2,t2)!=pliega(W,t):return False,'D devuelve %s %s'%(q,(''.join(map(str,W2)),t2,m2)),[]
    try:c=llama(list(W),t,'n','C')
    except Fuera as e:return False,'C: '+str(e),[]
    suc=[]
    for q,W2,t2,m2 in c:
        if q=='E' and m2=='n':suc.append(pliega(W2,t2))
        elif q=='B':
            try:c2=llama(list(W2),t2,m2,'C')
            except Fuera as e:return False,'C tras B: '+str(e),[]
            for q3,W3,t3,m3 in c2:
                if q3=='E' and m3=='n':suc.append(pliega(W3,t3))
                else:return False,'C tras B devuelve %s'%q3,[]
        else:return False,'C devuelve %s modo %s'%(q,m2),[]
    return True,'',suc
def cierre(ini,tope=400):
    vis={};pend=[pliega(*x) for x in ini]
    while pend:
        x=pend.pop()
        if x in vis:continue
        ok,raz,suc=q0(*x);vis[x]=(ok,raz,suc)
        if not ok:continue
        if len(vis)>tope:return vis,'TOPE'
        pend+=suc
    return vis,'cerrado'
if __name__=='__main__':
    ini=[((0,0),3),((0,1,1,0,0),3),((0,1,1,0,1),3),((0,1,1,0,1),2),((),0)]
    vis,est=cierre(ini)
    print(est,len(vis),'estados;',sum(1 for v in vis.values() if not v[0]),'fallan')
    for x,(ok,raz,suc) in sorted(vis.items(),key=lambda z:(len(z[0][0]),z[0])):
        print('%-14s t%d %s %s'%(''.join(map(str,x[0])) or '-',x[1],'ok ' if ok else 'FALLA',raz if not ok else sorted(set((''.join(map(str,a)) or '-',b) for a,b in suc))))
