"""Control del detector de P2 impares de alto_dirigido.c con un simulador aparte. Uso: prueba_detector.py BINARIO"""
import subprocess,sys,random
T={('A',0):(1,1,'B'),('A',1):(0,-1,'D'),('B',0):(0,-1,'C'),('B',1):(0,1,'E'),('C',0):(1,-1,'A'),('C',1):(0,1,'D'),('D',0):(0,1,'B'),('D',1):(0,-1,'D'),('E',0):(1,1,'C'),('E',1):(1,1,'F'),('F',0):(1,1,'A'),('F',1):None}
def sim(l,r,N,s='C'):
    t={i-len(l):int(c) for i,c in enumerate(l)};t.update({i:int(c) for i,c in enumerate(r)});h=0;imp=0;g=lambda i:t.get(i,0)
    for n in range(N):
        if s=='C' and [g(h-4),g(h-3),g(h-2),g(h-1),g(h),g(h+1),g(h+2)]==[1,1,0,1,0,1,1]:
            j=h-5
            while [g(j-2),g(j-1),g(j)]==[1,1,0]:j-=3
            imp+=[g(j-3),g(j-2),g(j-1),g(j)]==[1,0,1,0]
        q=T[(s,g(h))]
        if q is None:return n,imp
        t[h]=q[0];h+=q[1];s=q[2]
    return -1,imp
g=random.Random(3);tot=0;ok=0
for _ in range(300):
    l='10'+'1010'*g.randint(1,3)+''.join(g.choice(['1010','1000','110']) for _ in range(g.randint(0,3)))+'1'
    r=g.choice(['010','110','100'])+''.join(g.choice(['010','010','110','100','1010']) for _ in range(g.randint(1,8)))+'1'
    a,i=sim(l,r,20000);o=subprocess.run([sys.argv[1],'-t',l,r,'20000'],capture_output=True,text=True).stdout.split()
    tot+=i;ok+=(int(o[2].rstrip(','))==a and int(o[6])==i)
print('cintas iguales %d de 300, P2 impares en total %d'%(ok,tot));assert ok==300
# control positivo: la ventana impar que guardo paridad_epocas (resultados_paridad_epocas.txt), un solo paso
L,R='0001010001000100010101000100010101101101','011010101000'
a,i=sim(L,R,1);o=subprocess.run([sys.argv[1],'-t',L,R,'1'],capture_output=True,text=True).stdout.split()
print('ventana impar conocida: python %d, C %s'%(i,o[6]));assert i==1 and o[6]=='1'
L2=L[:-11]+'1000'+L[-7:];a,i=sim(L2,R,1);o=subprocess.run([sys.argv[1],'-t',L2,R,'1'],capture_output=True,text=True).stdout.split()
print('la misma con digito 0: python %d, C %s'%(i,o[6]));assert i==0 and o[6]=='0'
for k in (1,3,8):
    a,_=sim('10'+'1010'*k,'101011101',5000,'D');o=subprocess.run([sys.argv[1],'-t','10'+'1010'*k,'101011101','5000','D'],capture_output=True,text=True).stdout
    print('alto conocido k=%d: python %d, C: %s'%(k,a,o.strip()));assert a>=0 and o.split()[2].rstrip(',')==str(a)
