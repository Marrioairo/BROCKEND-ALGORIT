"""Arbol COMPLETO del transitorio, con oraculos a ambos lados.
Izq: Q0d / Q2 (tras la rotura). Der: RQ (entrada en C -> sale en A o D, sigue alineada); si entra en otro estado se revela un digito.
Q0d con entrada en A: se revela la primera fila (t6 b, detras Q0d; o t7, detras Q2)."""
import sys,collections
M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---"
T={('ABCDEF'[i//2],i%2):None if M[3*i:3*i+3]=='---' else (int(M[3*i]),1 if M[3*i+1]=='R' else -1,M[3*i+2]) for i in range(12)}
TOK={'0':'010','1':'110','2':'100','x':'1010','$':'1'}
FASES={'a010':('A','110'),'b000':('A','100'),'c100':('D','010')}
def lee_izq(prot,s):
    """s = celdas locales hasta el motor; antepone lo que garantiza la fila (Q0d: ..1 0 ; Q2: ..1). Devuelve (filas) o None"""
    s={'Q0d':'10','Q2':'1'}[prot]+s
    if not s.endswith('1'):return None
    s=s[:-1];f=''
    while s not in('','10'):          # '10' final = comienzo de fila cuyo resto esta en la cadena
        if s[-4:]in('1000','1010'):f=s[-2]+f;s=s[:-4]
        elif s[-3:]=='110':f='T'+f;s=s[:-3]
        else:return None
    return f+('' if s=='' else '')
def lee_der(s):
    z=''
    while True:
        if s[:3]=='010':z+='0';s=s[3:]
        elif s[:3]=='110':z+='1';s=s[3:]
        elif s[:4]=='1010':z+='x';s=s[4:]
        elif s[:3]=='100':z+='2';s=s[3:]
        else:return z,s
def paridad(f,z):
    i=z.rfind('x')
    if i>=0:return z[i+1:].count('1')%2
    d=[c for c in f if c!='T']
    return None if not d else (int(d[-1])+z.count('1'))%2
def explora(resp,fase,maxs=3000,lim=4000):
    q0,w=FASES[fase]
    pila=[({0:1,1:int(w[0]),2:int(w[1]),3:int(w[2])},0,q0,'','',{'D':'Q0d','F':'Q2','C':'Q2'}[resp],0,0,0)]
    fin=[]
    while pila:
        t,h,q,ds,cam,p,n,s,roto=pila.pop();t=dict(t)
        if len(fin)+len(pila)>lim:fin.append(('LIMITE',));break
        while True:
            lo,R=min(t),max(t)
            if s>maxs:fin.append(('LARGO',ds,cam,p,n,s,t,h,q));break
            if h>R:
                if q=='C' and not ds.endswith('$'):
                    for a in 'AD':pila.append((t,R,a,ds,cam+'r'+a,p,n,s,roto))
                elif ds.endswith('$'):
                    t[h]=0;continue
                else:
                    for k,v in TOK.items():
                        t2=dict(t)
                        for i,c in enumerate(v):t2[R+1+i]=int(c)
                        pila.append((t2,h,q,ds+k,cam+'('+q+k+')',p,n,s,roto))
                break
            if h<lo:
                if not roto:
                    if q=='D':q='B'
                    elif q=='C':q=resp;roto=1
                    else:fin.append(('PROT',ds,cam,p,n,s,t,h,q));break
                elif p=='Q0d' and q=='D':q='B'
                elif p=='Q0d' and q=='C':q='D';n+=1
                elif p=='Q2' and q in'AD':q='C';n+=1
                elif p=='Q0d':
                    for nom,cel,p2 in(('t6f','0100','Q0d'),('t6t','0101','Q0d'),('t7','0101','Q2')):
                        t2=dict(t)
                        for i,c in enumerate(cel):t2[lo-1-i]=int(c)
                        pila.append((t2,h,q,ds,cam+'<'+q+nom+'>',p2,n,s,roto))
                    break
                else:fin.append(('PROT',ds,cam,p,n,s,t,h,q));break
                h=lo;continue
            if roto and q=='C' and t[h]==0 and t.get(h+1)==1 and t.get(h+2)==0:
                f=lee_izq(p,''.join(str(t[i]) for i in range(lo,h)))
                if f is not None and f!='':
                    fin.append(('MOTOR',ds,cam,p,n,s,t,h,q,f)+lee_der(''.join(str(t[i]) for i in range(h+3,R+1))));break
            x=T[q,t[h]]
            if x is None:fin.append(('ALTO',ds,cam,p,n,s,t,h,q));break
            t[h]=x[0];h+=x[1];q=x[2];s+=1
    return fin
if __name__=='__main__':
    tot=collections.Counter()
    for resp in 'DFC':
        for f in FASES:
            r=explora(resp,f);print('##',resp,f,dict(collections.Counter(x[0] for x in r)))
            for x in sorted(r,key=lambda x:(len(x[2]),x[2]) if len(x)>2 else (0,'')):
                if x[0]=='MOTOR':
                    _,ds,cam,p,n,s,t,h,q,fi,z,rest=x;P=paridad(fi,z);tot[rest if not ds.endswith('$') else rest+'$',P]+=1
                    print('  %-28s %-3s llam %2d pasos %3d filas %-4s digitos %-4s resto %-4s P %s'%(cam or '-',p,n,s,fi,z or '-',rest or 'alineado',P))
                else:
                    c=''.join(str(x[6][i]) for i in sorted(x[6])) if len(x)>6 else '';print('  !!',x[:6],c,x[7:])
    print(tot)
