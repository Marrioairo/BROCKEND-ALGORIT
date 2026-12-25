# Sigue los arranques PEND de nacen.txt con 1,5e9 pasos. Uso: desde una carpeta con el binario ./nacen y nac_1..4.txt
import subprocess,sys,re
from concurrent.futures import ThreadPoolExecutor as P
sys.path.insert(0,'/home/user/BROCKEND-ALGORIT/bb6/p2largo/holgura')
from carrera import fichas
K='10'+'1010'*34;c=[]
for s in '1234':
    for l in open('nac_%s.txt'%s):
        if l.startswith('PEND'):_,a,b=l.split();c.append((a,b))
def f(q):
    a,b=q;o=subprocess.run(['./nacen','-t',K+a[-0:] if 0 else K+a,b,'1500000000'],capture_output=True,text=True).stdout.strip()
    return b,o
for b,o in P(4).map(f,c[:8]):
    v,_=fichas(b[3:]);print(b[:3],v,len(v),'3^n=%.1e'%3**len(v),o,flush=True)
