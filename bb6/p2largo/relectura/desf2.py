"""Version con la regla RQ del contador alineado tras el desfase (rs_llama). Desbordamiento con el contador derecho YA desfasado: igual que trans2 pero una de las regiones del contador puede ser
un desfase (una sola vez), o estar pegada al motor."""
import trans2 as t2, sys, collections
from filas import *
SL={'S0110':'0110','S1110':'1110','S0010':'0010','S1011':'10110'}
def corre(R0,q,t,maxn=6000):
    """R0 lista inicial de celdas derechas; usado: ya hubo desfase. Devuelve hojas."""
    hojas=[];pend=collections.deque([((),tuple(R0[0]),q,t,'n','',False,R0[1])]);vis=set()
    while pend:
        L,R,q,t,m,cam,fin,us=pend.popleft()
        if (L,R,q,t,m,fin,us) in vis:continue
        vis.add((L,R,q,t,m,fin,us))
        if len(vis)>maxn:hojas.append((cam,'TOPE',len(pend)));break
        L=list(L);R=list(R);s=0
        while True:
            Wn=L[::-1]
            if m=='n' and q=='C' and Wn[:1]==[1] and (R[:3] in t2.PAL or (not R and not fin)):
                p=t2.pliegues(Wn[1:],t)
                if p:hojas.append((cam,'MOTOR',('/'.join(p[0]) or '-','t%d'%t,'pal '+(''.join(map(str,R[:3])) or 'token'),'resto '+(''.join(map(str,R[3:])) or '-')+('$' if fin else ''),'desfase leido' if us else 'desfase mas alla')));break
            if not R:
                if fin:R=[0];continue
                if us and q=='C' and L:
                    # el resto del contador esta alineado: una entrada en C vuelve en A o D y lo deja alineado (rs_llama)
                    for sal in 'AD':pend.append((tuple(L[:-1]),(L[-1],),sal,t,m,cam+' rq'+sal,False,us))
                    break
                if m=='n' and q=='B' and Wn[:3]==[0,0,1]:
                    p=t2.pliegues(Wn[3:],t)
                    if p:hojas.append((cam,'B',('/'.join(p[0]) or '-','t%d'%t,us)));break
                ts=dict(t2.TOK)
                if not us:ts.update(SL);del ts['$']
                for k,v in ts.items():pend.append((tuple(L),tuple(cells(v)),q,t,m,cam+' '+k,k=='$',us or k[0]=='S'))
                break
            x=T[q,R[0]]
            if x is None:hojas.append((cam,'ALTO',''.join(map(str,L))+'['+q+']'+''.join(map(str,R))));break
            R[0]=x[0];q=x[2];s+=1
            if s>20000:hojas.append((cam,'LARGO',None));break
            if x[1]==1:L.append(R.pop(0))
            elif L:R.insert(0,L.pop())
            else:
                r=respuestas(t,m,q)
                if r is not None:
                    for sal,m2 in r:pend.append(((),tuple(R),sal,t,m2,cam+' %s>%s'%(q,sal),fin,us))
                    break
                if m!='n':hojas.append((cam,'FUERA %s t%d %s'%(m,t,q),None));break
                for n,(c,ty,nx) in ROWS.items():
                    if ty==t:
                        L2=cells(c)[::-1];pend.append((tuple(L2[:-1]),tuple([L2[-1]]+R),q,nx,'n',cam+' [%s]'%n,fin,us))
                break
    return hojas
def rot(f,a):
    L,R,q=t2.CASOS[f];L=list(L);R=list(R)
    while True:
        x=T[q,R[0]];R[0]=x[0];q=x[2]
        if x[1]==1:L.append(R.pop(0))
        elif L:R.insert(0,L.pop())
        elif q=='D':q='B'
        elif q=='C':return R,a
if __name__=='__main__':
    tot=collections.Counter()
    for a,t in (('D',3),('F',2),('C',2)):
        for f in 'abc':
            for nom,ex in [('',[])]+[(k,cells(v)) for k,v in SL.items()]:
                R,q=rot(f,a);h=corre((R+ex,bool(ex)),q,t)
                c=collections.Counter(k for _,k,_ in h);tot.update(c)
                print('##',a,f,nom or 'mas alla',dict(c))
                for cam,k,d in h:
                    if k not in('MOTOR','B'):print('    ',cam[-60:],k,d)
    print(tot)
