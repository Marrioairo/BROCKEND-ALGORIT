"""Para cada punto que pasa el criterio de find_start (desde la foto en la ultima visita al hub hasta que se mueve
el extremo izquierdo): lee la cadena Q0 a su izquierda, calcula casc (del otro equipo) y comprueba contra la maquina
desde ese punto, con el mismo codigo de comprobacion que su run_mode. Imprime por punto: paso, celda relativa al hub,
k, t, margen, resultado de casc y si coincide."""
import sys,os
sys.path.insert(0,os.getcwd())
from parse import wf_tokens, rparse
from casc import T, casc, rows_of, cells
def step(tape,p,s):
    tr=T[(s,tape.get(p,0))]
    if tr[0]:tape[p]=1
    else:tape.pop(p,None)
    return p+tr[1],tr[2]
def comprobar(tape,p,s):
    b=p-2;lo=min(tape)
    pre=''.join(str(tape.get(i,0)) for i in range(lo,b+1))
    words=[];i=2
    while i<len(pre):
        for w in ('1000','1010','110'):
            if pre.startswith(w,i):words.append(w);i+=len(w);break
        else:break
    if not pre.startswith('10') or i!=len(pre):return None
    k=0
    while k<len(words) and words[k]=='1010':k+=1
    rs=[('t1',None) if w=='110' else ('t0',w=='1010') for w in words[k:]][::-1]
    nT=sum(1 for x in rs if x[0]=='t1');marg=k-(4*nT+2)
    r=casc(rs,k)
    if r is None:return (k,nT,marg,'casc none',None)
    m,o=r;tape=dict(tape)
    cur=[];nn=0;pend=None;t=0;out=None
    while t<3000000:
        np_,ns=step(tape,p,s);t+=1
        if p==b+1 and np_==b:pend=ns
        elif p==b and np_==b+1:
            cur.append(ns);p,s=np_,ns
            if cur in (['B','E'],['B','B','E']):
                if nn==m:out=('abs',);break
                nn+=1;cur=[]
            elif cur not in (['B'],['B','B']):out=('brk',cur[-1]);break
            continue
        p,s=np_,ns
    if out is None:return (k,nT,marg,'sin resultado',None)
    post=''.join(str(tape.get(j,0)) for j in range(min(tape),b+1)).lstrip('0')
    want=('abs',) if o[0]=='abs' else ('brk',o[1])
    ok=nn==m and out==want and post==cells(rows_of(o)).lstrip('0')
    return (k,nT,marg,' '.join(want),ok)
want=set(sys.argv[2:]) if len(sys.argv)>2 else None
for l in open(sys.argv[1]):
    q=l.split()
    if q[0]!='0' or (want and q[1] not in want):continue
    pre,right=q[2],q[3];w=pre+'1'+right;tape={i:1 for i,c in enumerate(w) if c=='1'};lo=0;p=len(pre)+1;s='C';p0=p;n=0;res=[]
    while p>=lo and n<200000:
        c=tape.get(p,0)
        if s=='C' and abs(p-p0)<150 and tape.get(p-1,0)==1 and (c,tape.get(p+1,0),tape.get(p+2,0)) in ((0,1,0),(1,1,0),(0,0,0),(1,0,0)):
            r,_=wf_tokens(tape,lo,p-2,0);rr,_i=rparse(tape,p+3,max(tape))
            if r<=4 and rr<=1 and len(res)<16:
                x=comprobar(tape,p,s)
                if x:res.append((n,p-p0)+x)
        p,s=step(tape,p,s);n+=1
    print(q[1],len(res),res,flush=True)
