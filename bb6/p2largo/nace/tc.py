from gen_nace import *
from cierre import filas
# fase c, respuesta D: X = celdas (nearest first) c0..c3 delante de Xp
for cel,P in (([0,1,0,0],'Q0d'),([0,1,0,1],'Q0d'),([0,1,0,1],'Q2')):
    op=[([('brk','h','D','Xp',cel)]+[(P,f'h{i+1}',f'X{i+1}' if i else 'X1') for i in range(k)][:k],'L Xp'+''.join(f' X{i+1}' for i in range(k)),' (h : Brk .D L '+tape(cel,'Xp')+')'+''.join(f' (h{i+1} : {P} {"Xp" if i==0 else "X"+str(i)} X{i+1})' for i in range(k))) for k in range(6)]
    # corregir cadena de nombres
    op=[([e if e[0]=='brk' else (e[0],e[1],e[2]) for e in pr],v,hh) for pr,v,hh in op]
    for pr,v,hh in op:
        prr=[pr[0]]+[(P,f'h{i}',f'X{i}') for i in range(1,len(pr))]
        try:
            r=teo('x','','1010','D',fr,prr,v,hh);print(cel,P,'->',r[1]);break
        except Fallo as e:last=e
    else:print(cel,P,'FALLO',last)
