from gen_nace import *
def ops(resp,prev):
    """prev=True: incluye la rotura"""
    o=[]
    P='Q0d' if resp=='D' else 'Q2'
    for k in range(0,13):
        nom=['L']+(['X'] if prev else [])+[f'X{i}' for i in range(1,k+1)]
        cad=(['X'] if prev else ['L'])+[f'X{i}' for i in range(1,k+1)]
        pr=([('brk','h',resp,'X')] if prev else [])+[(P,f'h{i+1}',cad[i+1]) for i in range(k)]
        hh=(f' (h : Brk .{resp} L X)' if prev else '')+''.join(f' (h{i+1} : {P} {cad[i]} {cad[i+1]})' for i in range(k))
        o.append((pr,' '.join(nom),hh))
    return o
INI=[('a','1','110','A'),('b','1','100','A'),('c','1','010','D')]
TK={'0':'010','1':'110','2':'100','x':'1010','f':'100000000'}
if __name__=='__main__':
    for resp in 'DF':
        ext=('10' if resp=='D' else '1')
        vis={};pend=[]
        for f,i,d,q in INI:
            r=busca(f'{resp}_{f}','',i+d,q,ops(resp,True));print(resp,f,'->',r[1]);
            if isinstance(r[1],tuple):pend.append(r[1][1:])
        while pend:
            izq,der,q=pend.pop(0)
            if (izq,der,q) in vis or der:continue
            vis[izq,der,q]=1
            from cierre import filas
            f,c=filas(ext+izq)
            if (q=='C' and c=='1') or (q=='B' and c=='100'):print('   fin',izq,q,'filas',f or '-');continue
            L=[(k,izq,v,q) for k,v in TK.items()] if q!='C' else [('rA',izq,'','A'),('rD',izq,'','D')]
            for k,a,b,qq in L:
                if q=='C':r=busca('x',a[:-1],a[-1],qq,ops(resp,False))
                else:r=busca('x',a,b,qq,ops(resp,False),lambda t,h,q:h==len(t) or(q=='C' and t[h:h+3]==[0,1,0] and filas(ext+''.join(map(str,t[:h])))[1]=='1'))
                print('  ',izq,q,k,'->',r[1])
                if isinstance(r[1],tuple):pend.append(r[1][1:])
    print('modo B, retorno de a0')
    for a in 'AD':print(a,busca('x','10001110','1',a,Q0op)[1])
    print('fin',busca('x','100','1'+'0'*12,'B',Q0op,lambda t,h,q:q=='C' and h>0 and filas(''.join(map(str,t[:h])))[1]=='1')[1])
