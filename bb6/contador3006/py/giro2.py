"""giro2.py — giros que van mas a la izquierda, borde de la cinta y Y pequeña.  uso: python3 giro2.py"""
from giro import *
Y=9
for (s,x,al) in (('1',0,(0,1,2,3)),('0',0,(0,)),('1',1,(0,))):
  for a in al:
    for t in 'S01':
      for c in (0,1,2,3):
        r=turn(b(c)+SEP[t]+b(a)+SEP[s]+b(x)+'0',Y)
        print('%d %s %d %s %d 0 | -> %s %s'%(c,t,a,s,x,r[0],tok(r[1]) if r[0]!='SALE' else r[1]))
print('BORDE')
for L in ['']+[b(x)+d for x in range(4) for d in '01']+[b(a)+SEP[s]+b(x)+'0' for a in (0,1,2) for s in 'S01' for x in (0,1)]:
    r=turn('0'*30+L,Y); print(tok(L),'| ->',r[0],tok(r[1].lstrip('0')))
print('Y pequeño')
for Y in (0,1,2,3):
  for L,nm in ((b(3)+SEP['S']+'0','3 S 0 0'),(b(3)+'0'+'0','3 0 0 0'),(b(3)+'1'+'10'+'0','3 1 1 0'),('0'*20,'borde'),(b(3)+SEP['S']+'100','3 S 1 0'),(b(3)+'0100','3 0 1 0'),(b(3)+'11','3 1 0 1'),(b(3)+'0','3 0')):
    r=turn(L,Y); print(Y,nm,r[0],tok(r[1].lstrip('0')) , 'crudo',r[1][-14:])
