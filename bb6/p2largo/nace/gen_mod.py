"""Escribe MarNaceReglas.lean: transiciones del transitorio (generado)."""
import sys
from gen_nace import *
from tabla1 import ops
from cierre import filas
CAB='''import MarSuma

/-! Proyecto de MAR (TecNM), con Claude. Generado por gen_mod.py; no editar a mano.
Transiciones del transitorio tras un desbordamiento, con la cadena izquierda abstracta.
`b*`, `a*`, `d*`: modo B. `D_*`: la cadena respondio D. `F_*`, `C_*`: respondio F o C.
Usa definiciones de fractal-geometry-explorer/busy-beaver-explorer (commit 050be45). -/

namespace H122751

open TM
'''
out=[CAB];tab=[]
def pon(nom,izq,der,q,op,fin):
    r=busca(nom,izq,der,q,op,fin)
    if r[0] is None:raise SystemExit(f'{nom}: {r[1]}')
    out.append(r[0]);tab.append((nom,r[1]))
def fin(ext,minh=1):
    return lambda t,h,q:h==len(t) or (h>=minh and q=='C' and t[h:h+3]==[0,1,0] and filas(ext+''.join(map(str,t[:h])))[1]=='1')
Z='0'*12
for n,i,q in(('b','100','B'),('a','100011','A'),('d','101010','D')):
    for k,v in(('0','010'),('1','110'),('2','100'),('x','1010'),('f','1'+Z)):pon(n+k,i,v,q,Q0op,fin(''))
for a in 'AD':pon('a0r'+a,'10001110','1',a,Q0op,fr)
# etapa 1
for n,d,q in(('a','110','A'),('b','100','A')):pon('D_'+n,'','1'+d,q,ops('D',True),fr)
# fase c con D: se revela la celda '1 0' (X = wo Y)
def Dc():
    t=[1,0,1,0,1,0];return t
from gen_nace import corre
t=[1,0,1,0,1,0]
a,f=corre(t,1,'A',fr,'Y','R',[],None,0,1);pon2=f[0]
out.append('theorem D_c (Y R : Tape) :\n    Reach %s\n      %s := by\n%s'%(conf(t,1,'Y','R','A'),conf(pon2[1],pon2[2],'Y','R',pon2[3]),'\n'.join(a)));tab.append(('D_c',pon2))
for n,i,q in(('D3','0011','A'),('D4','1010','D')):
    for k,v in(('0','010'),('1','110'),('2','100'),('x','1010'),('f','1'+Z)):pon(n+k,i,v,q,ops('D',False),fin('10'))
for a in 'AD':pon('D5r'+a,'001110','1',a,ops('D',False),fr)
for s in 'FC':
    for n,d,q in(('a','110','A'),('b','100','A'),('c','010','D')):pon(f'{s}_{n}','','1'+d,q,ops(s,True),fr)
for k,v in(('0','010'),('1','110'),('2','100'),('x','1010'),('f','1'+Z)):pon('F4'+k,'1010',v,'D',ops('F',False),fin('1',0))
for a in 'AD':pon('F5r'+a,'110','1',a,ops('F',False),fr)
out.append('end H122751\n')
open(sys.argv[1],'w').write('\n\n'.join(out))
for n,r in tab:print(n,r[0],''.join(map(str,r[1])) if not isinstance(r[1],str) else r[1],*r[2:])
