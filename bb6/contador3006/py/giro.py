"""giro.py — giros de la señal en un defecto, celda a celda, para contextos izquierdos pequeños.
La salida es: contexto | Y -> estado de salida y cinta que queda.  uso: python3 giro.py"""
import itertools
TAB="1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---".split('_')
def tok(s):
    out='';i=0;run=0
    res=[]
    while i<len(s):
        if s[i:i+5]=='01100': 
            if run: res.append('<%d>'%run); run=0
            res.append('S'); i+=5; continue
        if s[i:i+2]=='10': run+=1;i+=2;continue
        if run: res.append('<%d>'%run);run=0
        res.append(s[i]);i+=1
    if run: res.append('<%d>'%run)
    return ' '.join(res)
def turn(left,Y,maxn=5000):
    # cells: left | 1 (10)^Y 1 ; head A on the 1. '?' marks unknown left
    t=['?']+list(left)+['1']+list('10'*Y)+['1'];p=1+len(left);q=0;end=len(t);n=0
    while n<maxn:
        if p==end: return ('%s'%'ABCDEF'[q],''.join(t[1:]),n)
        if t[p]=='?': return ('SALE','ABCDEF'[q]+' '+''.join(t[1:]),n)
        a=TAB[q][3*int(t[p]):][:3]
        if a=='---': return ('HALT',''.join(t[1:]),n)
        t[p]=a[0];p+=1 if a[1]=='R' else -1;q='ABCDEF'.index(a[2]);n+=1
    return ('?','',n)
def b(n): return '10'*n
SEP={'S':'01100','0':'0','1':'1'}
if __name__=='__main__':
    for Y in (0,1,2,5):
        print('=== Y',Y)
        for d in '10':
            for x in range(0,4):
                for s in 'S01':
                    for x2 in ([0,1,2,3] if x<2 and d=='0' else [2]):
                        L=b(x2)+SEP[s]+b(x)+d
                        r=turn(L,Y)
                        print('%d %s %d %s | %d -> %s %s'%(x2,s,x,d,Y,r[0],tok(r[1]) if r[0]!='SALE' else r[1]))
