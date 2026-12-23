"""Todas las hojas del transitorio (etapa 1), con fin 'motor en contador alineado' (ENG2)."""
from front import avanza
from cierre import filas
from simb2 import TOK
import collections
PRE={'Q0d':'10','Q2':'1'}
def hojas(resp,f):
    q0,w={'a010':('A','110'),'b000':('A','100'),'c100':('D','010')}[f]
    ini={0:1,1:int(w[0]),2:int(w[1]),3:int(w[2])}
    out=[];pend=[(f,r) for r in avanza(ini,0,q0,{'D':'Q0d','F':'Q2','C':'Q2'}[resp],0,resp)];vis=set()
    while pend:
        cam,r=pend.pop(0)
        if r[0]!='FR':out.append((cam,r[0],r[1:]));continue
        _,q,t,p,ro,_=r;s=''.join(str(t[i]) for i in sorted(t))
        if not ro:out.append((cam,'SINROTURA',s));continue
        if len(out)+len(pend)>3000:out.append((cam,'TOPE',''));break
        g,c=filas(PRE[p]+s)
        if q=='B' and c=='100':out.append((cam,'B(L)',(p,s,g)));continue
        if q=='C' and c=='1' and g:
            if ('E',s,p) in vis:out.append((cam,'REPETIDA',s));continue
            # induccion en bloques x iniciales: si el estado previo E era s sin su '0001' final... (aqui: s acaba en 0001 tras [x])
            if cam.endswith('[x]') and any(('E',s[:-4],p)==v for v in vis) and s.endswith('0001'):
                out.append((cam,'IND-x',(p,s[:-4]+'+0001*')));continue
            vis.add(('E',s,p))
            out.append((cam+' [dig|fin]','ENG2',(p,s,g)))
            # primer token x: se destapan sus 4 celdas y se sigue simulando
            R=max(t);t2=dict(t)
            for i,ch in enumerate('1010'):t2[R+1+i]=int(ch)
            pend+=[(cam+' [x]',x) for x in avanza(t2,R+1,'C',p,ro,resp)];continue
        if (q,s,p) in vis:out.append((cam,'CICLO',(q,s,p)));continue
        vis.add((q,s,p));R=max(t)
        if q=='C':
            for a in 'AD':pend+=[(cam+' r'+a,x) for x in avanza(t,R,a,p,ro,resp)]
        else:
            for k,v in TOK.items():
                t2=dict(t)
                for i,ch in enumerate(v+('0'*8 if k=='$' else '')):t2[R+1+i]=int(ch)
                pend+=[(cam+' '+k,x) for x in avanza(t2,R+1,q,p,ro,resp)]
    return out
if __name__=='__main__':
    for resp in 'DFC':
        for f in ('a010','b000','c100'):
            h=hojas(resp,f);print('##',resp,f,dict(collections.Counter(x[1] for x in h)))
            vis=set()
            for cam,k,d in h:
                key=(k,str(d))
                if key in vis:continue
                vis.add(key);print('   %-22s %-5s %s'%(cam,k,d))
