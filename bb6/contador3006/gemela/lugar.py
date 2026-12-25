"""lugar.py (MAR, TecNM): cuenta el bloque que hay a la izquierda del cursor varado en cada linea BIRTH mid-hop.
uso: python3 -I lugar.py ../resultados/gemela_q5000.txt"""
import re,sys
from collections import Counter
F=sys.argv[1]
c=Counter(); primero=Counter(); mal=[]; n=0; marca=Counter(); minN=None
for l in open(F):
    if not l.startswith('BIRTH mid-hop'): continue
    n+=1; cuerpo=l.split('|',1)[1].strip()
    marca[bool(re.search(r'0 a 1 1 a',cuerpo))]+=1
    i=cuerpo.find('0 a 1 1 a')
    if i<0: mal.append(l[:260]); continue
    izq=cuerpo[:i].strip()
    m=re.search(r'(\(b a(?:\^(\d+))?\)\^(\S+)|b a(?:\^(\d+))?)$',izq)
    if not m: mal.append(l[:260]); continue
    v=m.group(2) or m.group(4) or '1'; c[('serie' if m.group(1)[0]=='(' else 'suelto',v)]+=1
    primero[re.sub(r'\d{3,}\S*','N',re.sub(r'\^\d+\.\.\(\d+d\)','^N',izq))]+=1
print('nacimientos',n,'con 0 a 1 1 a',dict(marca)); print(dict(c)); print(primero.most_common(12)); print(len(mal),*mal[:6],sep='\n')
