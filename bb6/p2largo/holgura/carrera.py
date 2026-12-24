"""Longitud del contador derecho frente a la holgura izquierda. Uso: carrera.py CONTEXTOS (ver ESPECIFICACION.md)"""
import sys,gzip,math,collections
L=math.log2(3)
def fichas(r):
    """fichas alineadas de r y lo que queda sin leer"""
    v=[];i=0
    while i<len(r):
        for a,b in (('1010','x'),('010','0'),('110','1'),('100','2')):
            if r.startswith(a,i):v.append(b);i+=len(a);break
        else:break
    return ''.join(v),r[i:]
assert fichas('010110100'+'1010'+'0110')==('012x','0110') and fichas('1010010')==('x0','')
def phi(pre):
    i=2;d=t=0
    while i<len(pre):
        if pre.startswith('110',i):t+=1;i+=3
        elif pre.startswith(('1000','1010'),i):d+=1;i+=4
        else:return None
    return d-L*t
if __name__=='__main__':
    F=[]
    for l in gzip.open(sys.argv[1],'rt'):
        p=l.split()
        if p[0]!='0':continue
        v,q=fichas(p[3][3:]);z=len(v)-len(v.lstrip('0x'));F.append((int(p[1]),phi(p[2]),len(v),z,q[:8],len(q)))
    print('i, phi/1.585, n alineado, prefijo 0|x, resto')
    for f in F[::max(1,len(F)//20)]:print('%4d %7.1f %5d %3d  %s (%d celdas)'%(f[0],f[1]/L,f[2],f[3],f[4],f[5]))
    print('n+1 supera phi/1.585 en',sum(f[2]+1>f[1]/L for f in F),'de',len(F))
    print('prefijo 0|x (longitud: veces):',sorted(collections.Counter(f[3] for f in F).items()))
    m=min(F,key=lambda f:f[1]/L-f[3]-1);print('peor distancia phi/1.585 - (prefijo+1): %.1f en %d'%(m[1]/L-m[3]-1,m[0]))
    print('contador con resto de mas de 2 celdas (desfase dentro):',sum(f[5]>2 for f in F))
