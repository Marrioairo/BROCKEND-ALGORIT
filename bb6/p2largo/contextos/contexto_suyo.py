"""Contextos en el inicio de motor con el criterio del otro equipo (casc.py run_mode, find_start): desde cada linea
T (fin de salto, justo antes del desbordamiento), la primera llamada en C, a menos de 150 celdas de la cabeza, con un
1 a la izquierda, palabra de motor, y la cinta a su izquierda bien formada (wf_tokens <= 4) y la de su derecha
legible como contador (rparse <= 1). Imprime "0 i pre right" (formato de dump.c), i = -(celda izquierda)/2.
Uso (desde su py/transient): PREOV=lineas_T.txt python3 contexto_suyo.py"""
import sys,os
sys.path.insert(0,os.getcwd())
from sim import load
from parse import wf_tokens, rparse
from casc import T
def step(tape,p,s):
    tr=T[(s,tape.get(p,0))]
    if tr[0]:tape[p]=1
    else:tape.pop(p,None)
    return p+tr[1],tr[2]
n=len([l for l in open(os.environ['PREOV']) if l.strip()])
for li in range(n):
    tape,p,s,lo,hi=load(li);p0=p;ok=False
    while p>=lo:
        c=tape.get(p,0)
        if s=='C' and abs(p-p0)<150 and tape.get(p-1,0)==1 and (c,tape.get(p+1,0),tape.get(p+2,0)) in ((0,1,0),(1,1,0),(0,0,0),(1,0,0)):
            r,_=wf_tokens(tape,lo,p-2,0);rr,_i=rparse(tape,p+3,max(tape))
            if r<=4 and rr<=1:ok=True;break
        p,s=step(tape,p,s)
    if not ok:print('SIN',-lo//2);continue
    a=min(tape);e=max(tape)
    pre=''.join(str(tape.get(i,0)) for i in range(a,p-1))
    right=''.join(str(tape.get(i,0)) for i in range(p,e+1))
    print('0',-lo//2,pre,right,flush=True)
