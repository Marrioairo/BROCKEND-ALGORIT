# Desde la linea P del desbordamiento i: traza las visitas en C a celdas con palabra de motor y 1 a la izquierda,
# desde el ultimo inicio en la celda E (mio) hasta que se mueve el extremo izquierdo; y la cinta en ambos momentos.
import sys
Tm={('A',0):(1,1,'B'),('A',1):(0,-1,'D'),('B',0):(0,-1,'C'),('B',1):(0,1,'E'),('C',0):(1,-1,'A'),('C',1):(0,1,'D'),
   ('D',0):(0,1,'B'),('D',1):(0,-1,'D'),('E',0):(1,1,'C'),('E',1):(1,1,'F'),('F',0):(1,1,'A'),('F',1):None}
LO=int(sys.argv[1]);E=int(sys.argv[2]);SU=int(sys.argv[3])
for l in open('/tmp/claude-0/s/932396726795/scratchpad/bj/runp.log'):
    p=l.split()
    if p[0]=='P' and int(p[2])==LO:break
t0=int(p[1]);lo=int(p[2]);pos=int(p[3]);s=p[4];cells=p[6]
tape={lo+i:1 for i,c in enumerate(cells) if c=='1'}
left=min(tape);hist=[]
t=0
while pos>=left:
    if s=='C':hist.append((t,pos))
    tr=Tm[(s,tape.get(pos,0))]
    if tr[0]:tape[pos]=1
    else:tape.pop(pos,None)
    pos+=tr[1];s=tr[2];t+=1
    if t>10**7:break
lastE=max(tt for tt,pp in hist if pp==E)
print('ultimo C en mi celda',E,'paso',t0+lastE,'; despues, visitas en C a celdas >= su celda',SU,':')
print([ (t0+tt,pp) for tt,pp in hist if tt>lastE and pp>=SU][:20])
