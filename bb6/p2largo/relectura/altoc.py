M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---"
T={('ABCDEF'[i//2],i%2):None if M[3*i:3*i+3]=='---' else (int(M[3*i]),1 if M[3*i+1]=='R' else -1,M[3*i+2]) for i in range(12)}
def run(left,head_and_right,q,N=10**6):
    t=dict();o=0
    for i,c in enumerate(left[::-1]):t[-1-i]=int(c)
    for i,c in enumerate(head_and_right):t[i]=int(c)
    h=0
    for s in range(N):
        x=T[q,t.get(h,0)]
        if x is None:return 'ALTO',s,h
        t[h]=x[0];h+=x[1];q=x[2]
    return 'sigue',N,h
import itertools
for k in (1,2,3,5,8):
  for cont in ('1','0101','1101','1001','01010101','101001'):   # contador tras el desfase (celdas)
    # izquierda: 10 (1010)^k ; cabeza en la celda 1 del pie, estado D, palabra 010, desfase 1110
    r=run('10'+'1010'*k,'1'+'010'+'1110'+cont,'D')
    print(k,cont,r)
