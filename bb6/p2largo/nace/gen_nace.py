"""Genera Lean: cada transicion del arbol del transitorio, como Reach entre configuraciones con cadena izquierda abstracta.
Protocolos de L: Q0 (llamadas normales), Q0d, Q2 (tras rotura), o Brk a (la llamada que desborda) seguido de otro."""
import sys
from simb2 import T,TOK
def cs(b):return 'true' if b else 'false'
def tape(cells,base):
    s=base
    for c in reversed(cells):s=f'cons {cs(c)} ({s})'
    return s
def conf(t,h,L,R,q):
    n=len(t)
    if h<0:
        return f'⟨tail {L}, cons ({L} 0) ({tape(t,R)}), .{q}⟩'
    return f'⟨{tape(t[:h][::-1],L)}, {tape(t[h:],R)}, .{q}⟩'
class Fallo(Exception):pass
def corre(t,h,q,fin,L,R,prot,hip,nL,ind,maxs=400):
    """t lista de celdas; fin(t,h,q)->bool; prot lista de protocolos restantes de L; devuelve (lineas de prueba, L final, t,h,q)"""
    t=list(t);s=0;ini=conf(t,h,L,R,q);pr=[]
    sp='  '*ind
    def seg():
        return f'(⟨{s}, rfl⟩ : Reach {ini} {conf(t,h,L,R,q)})'
    while True:
        if s+len(pr)>0 and fin(t,h,q):
            pr.append(seg());return cierra(pr,sp),[(L,list(t),h,q)]
        if h<0:
            pr.append(seg())
            if not prot:raise Fallo('sin protocolo')
            p=prot[0];dere=tape(t,R)
            if p[0]=='brk':
                if q=='D':pr.append(f'({p[1]}.1 ({dere}))');q='B'
                elif q=='C':
                    pr.append(f'({p[1]}.2 ({dere}))');q=p[2];prot=prot[1:]
                    if len(p)>4:
                        cel=p[4];L=p[3];t=cel[::-1]+t;h=len(cel)-1
                        s=0;ini=conf(t,h,L,R,q);continue
                    L=p[3]
                else:raise Fallo('brk '+q)
            elif p[0]=='Q0d':
                if q=='D':pr.append(f'({p[1]}.1 ({dere}))');q='B'
                elif q=='C':pr.append(f'({p[1]}.2 ({dere}))');q='D';L=p[2];prot=prot[1:]
                else:raise Fallo('Q0d '+q)
            elif p[0]=='Q2':
                if q not in 'AD':raise Fallo('Q2 '+q)
                pr.append(f'({p[1]}.{1 if q=="A" else 2} ({dere}))');q='C';L=p[2];prot=prot[1:]
            elif p[0]=='Q0':
                if q=='D':pr.append(f'({p[1]}.1 ({dere}))');q='B'
                elif q=='C':
                    c=p[1]
                    # dos alternativas
                    a1,f1=corre(t,0,'E',fin,p[2],R,prot[1:],hip,nL,ind+1)
                    M=p[2]+'m'
                    a2,f2=corre_mid(t,0,'B',fin,M,R,p,prot[1:],c,ind+1)
                    if f1!=f2:raise Fallo('alternativas distintas %s %s'%(f1,f2))
                    l=[sp+'refine '+' '.join(f'reach_trans {x} (' for x in pr)+'?_'+')'*len(pr),
                       sp+f'rcases {c}.2 with a | ⟨{M}, a, b⟩',
                       sp+f'· refine reach_trans (a ({dere})) ?_']+a1+[sp+f'· refine reach_trans (a ({dere})) ?_']+a2
                    return l,f1
                else:raise Fallo('Q0 '+q)
            h=0;s=0;ini=conf(t,h,L,R,q);continue
        if h>=len(t):raise Fallo('frontera derecha %s %s'%(q,t))
        x=T[q,t[h]]
        if x is None:raise Fallo('ALTO')
        t[h]=x[0];h+=x[1];q=x[2];s+=1
        if s>maxs:raise Fallo('largo')
def corre_mid(t,h,q,fin,M,R,p,resto,c,ind):
    t=list(t);s=0;ini=conf(t,h,M,R,q);sp='  '*ind
    while h>=0:
        x=T[q,t[h]];t[h]=x[0];h+=x[1];q=x[2];s+=1
        if h>=len(t):raise Fallo('mid sale')
    if q!='C':raise Fallo('mid '+q)
    l=[sp+f'refine reach_trans (⟨{s}, rfl⟩ : Reach {ini} {conf(t,h,M,R,q)}) ?_',sp+f'refine reach_trans (b ({tape(t,R)})) ?_']
    a,f=corre(t,0,'E',fin,p[2],R,resto,None,0,ind)
    return l+a,f
def cierra(pr,sp):
    e=pr[-1]
    for x in reversed(pr[:-1]):e=f'reach_trans {x} ({e})'
    return [sp+'exact '+e]
def teo(nom,izq,der,q,fin,prot,vars_,hips,doc=''):
    """izq: celdas de izquierda a derecha; cabeza en la primera celda de der"""
    t=[int(c) for c in izq+der];h=len(izq)
    a,f=corre(t,h,q,fin,'L','R',prot,None,0,1)
    L,t2,h2,q2=f[0]
    st=f'theorem {nom} ({vars_} R : Tape){hips} :\n    Reach {conf(t,h,"L","R",q)}\n      {conf(t2,h2,L,"R",q2)} := by'
    return '\n'.join(([f'/-- {doc} -/'] if doc else [])+[st]+a),(L,''.join(map(str,t2[:h2])),''.join(map(str,t2[h2:])),q2)
fr=lambda t,h,q:h==len(t)
def busca(nom,izq,der,q,opciones,fin=fr):
    for prot,vars_,hips in opciones:
        try:return teo(nom,izq,der,q,fin,prot,vars_,hips)
        except Fallo as e:err=e
    return None,str(err)
Q0op=[([], 'L',''),([('Q0','h','L1')],'L L1',' (h : Q0 L L1)'),([('Q0','h','L1'),('Q0','h2','L2')],'L L1 L2',' (h : Q0 L L1) (h2 : Q0 L1 L2)')]
if __name__=='__main__':
    # etapa 2: nodo B
    def motor(t,h,q):
        from cierre import filas
        return h==len(t) or (q=='C' and t[h:h+3]==[0,1,0] and filas(''.join(map(str,t[:h])))[1]=='1')
    for nom,izq,der,q in [('b0','100','010','B'),('bx','100','1010','B'),('b1','100','110','B'),('b2','100','100','B'),
        ('a0','100011','010','A'),('a1','100011','110','A'),('a2','100011','100','A'),('ax','100011','1010','A'),
        ('d0','101010','010','D'),('d1','101010','110','D'),('d2','101010','100','D'),('dx','101010','1010','D'),
        ('bf','100','10000','B'),('af','100011','10000','A'),('df','101010','10000','D')]:
        r=busca(nom,izq,der,q,Q0op,motor);print(nom,izq,der,q,'->',r[1])
