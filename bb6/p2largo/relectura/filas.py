"""Explorador por filas. Una cinta izquierda es (W, t): celdas locales W (la mas cercana primero) delante de una cadena
re-tipada cuya fila de cabeza es de tipo t; la cadena responde con el protocolo QT t y, si la maquina lee sus celdas
fuera de protocolo, se desdobla su fila de cabeza (todas las filas de tipo t)."""
import sys
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','nace'))
from simb2 import T
ROWS={ # nombre: (celdas mas cercana primero, ty, nx)
 't0f':('0001',0,0),'t0t':('0101',0,0),'t1':('011',0,0),'t2f':('00',0,3),'t2t':('01',0,3),'t3':('0110',0,1),
 't4f':('000',0,2),'t4t':('010',0,2),'t5':('01',0,2),'t6f':('0100',3,3),'t6t':('0101',3,3),'t7':('0101',3,2),
 't8f':('001',1,0),'t8t':('101',1,0),'t9':('11',1,0),'t10f':('0',1,3),'t10t':('1',1,3),'t11f':('0010',1,1),'t11t':('1010',1,1),
 't12':('110',1,1),'t13f':('00',1,2),'t13t':('10',1,2),'t14':('1',1,2),'t15':('1011',2,0),'t16f':('100',2,3),'t16t':('101',2,3),
 't17f':('1000',2,2),'t17t':('1010',2,2),'t18':('101',2,2),'j':('011',0,2)}
def cells(s):return [int(c) for c in s]
# protocolos: estado de entrada -> lista de alternativas; cada alternativa es una lista de (estado esperado de salida, siguiente estado de entrada o None)
# Q0: D->B (sin cambio); C->E, o C->B y luego otra C->E
def respuestas(t,m,q):
    """(tipo, modo) y estado de entrada -> lista de (estado de salida, modo nuevo). Modos: 'n' normal; 'h' (Q0: tras C->B);
    'a','b' (Q1: tras A->D, tras C->D)."""
    if t==0:
        if m=='n' and q=='D':return [('B','n')]
        if m=='n' and q=='C':return [('E','n'),('B','h')]
        if m=='h' and q=='C':return [('E','n')]
    if t==1:
        if m=='n' and q=='A':return [('B','n'),('D','a')]
        if m=='a' and q=='D':return [('B','a')]
        if m=='a' and q=='C':return [('D','b')]
        if m=='b' and q=='A':return [('B','n')]
    if t==2 and m=='n' and q in 'AD':return [('C','n')]
    if t==3 and m=='n':
        if q=='D':return [('B','n')]
        if q=='C':return [('D','n')]
    return None
class Fuera(Exception):pass
MAXP=8
def llama(W,t,m,q,maxs=3000,maxw=40):
    """La cabeza entra en W[0] en estado q, viniendo de la derecha. Devuelve el conjunto de (q', W', t', m') al salir por
    la derecha de W. Las llamadas a la cola siguen su protocolo; si no aplica y la cola esta en modo normal, se desdobla
    su fila de cabeza (todas las filas del tipo)."""
    out=set()
    pend=[(tuple(W),t,m,q,0,0)]
    vis=set()
    while pend:
        W,t,m,q,h,s=pend.pop()
        if (W,t,m,q,h) in vis:continue
        vis.add((W,t,m,q,h));W=list(W)
        while 0<=h<len(W):
            x=T[q,W[h]]
            if x is None:raise Fuera('ALTO en %s'%''.join(map(str,W)))
            W[h]=x[0];q=x[2];h-=x[1];s+=1
            if s>maxs:raise Fuera('largo')
        if h<0:out.add((q,tuple(W),t,m));continue
        r=respuestas(t,m,q)
        if r is not None:
            for sal,m2 in r:pend.append((tuple(W),t,m2,sal,len(W)-1,s))
            continue
        if m!='n':raise Fuera('fuera de protocolo en modo %s: tipo %d estado %s'%(m,t,q))
        if len(W)>maxw:raise Fuera('demasiado profundo')
        for n,(c,ty,nx) in ROWS.items():
            if ty==t:pend.append((tuple(W+cells(c)),nx,'n',q,len(W),s))
    return out
