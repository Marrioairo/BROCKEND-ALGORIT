"""Prueba 2: elige debe marcar ALTO exactamente cuando un simulador independiente se detiene. Uso: prueba_alto.py ELIGE"""
import subprocess,sys,random
T={('A',0):(1,1,'B'),('A',1):(0,-1,'D'),('B',0):(0,-1,'C'),('B',1):(0,1,'E'),('C',0):(1,-1,'A'),('C',1):(0,1,'D'),
   ('D',0):(0,1,'B'),('D',1):(0,-1,'D'),('E',0):(1,1,'C'),('E',1):(1,1,'F'),('F',0):(1,1,'A'),('F',1):None}
rng=random.Random(5);c={}
for _ in range(250):
    pre='10'+'1010'*rng.randint(0,3)+''.join(rng.choice(['1000','1010','110']) for _ in range(rng.randint(0,3)))
    ri=rng.choice(['010','000'])+''.join(rng.choice(['010','110','1010','100']) for _ in range(rng.randint(0,3)))+rng.choice(['0110','1110','010'])+''.join(rng.choice(['010','110','100']) for _ in range(rng.randint(0,3)))+'1'
    tp={i:1 for i,x in enumerate(pre+'1'+ri) if x=='1'};p=len(pre)+1;s='C';alto=False
    for _ in range(20000):
        r=T[(s,tp.get(p,0))]
        if r is None:alto=True;break
        tp[p]=r[0];p+=r[1];s=r[2]
    o=subprocess.run([sys.argv[1],'0','1','30','20000'],input=pre+' '+ri+'\n',capture_output=True,text=True).stdout
    k=(alto,'ALTO' in o);c[k]=c.get(k,0)+1
print('(simulador aparte, elige):',c);assert c.get((True,True),0)>5 and not c.get((True,False)) and not c.get((False,True))
