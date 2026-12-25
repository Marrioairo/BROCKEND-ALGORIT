import re,collections,sys
def rows(w):
    if not w.startswith('10'):return None
    b=w[2:];o=[]
    m=re.fullmatch(r'(?:1000|1010|110)*',b)
    if not m:return None
    i=len(b)
    # lectura desde el extremo
    i=0
    while i<len(b):
        for x,n in(('1000','0'),('1010','1'),('110','M')):
            if b.startswith(x,i):o.append(n);i+=len(x);break
        else:return None
    return o
def absorbe3(o):
    n=3
    for x in reversed(o):n=3*n if x=='M' else ((x=='1')+n)//2
    return n==0
def clase(w):
    o=rows(w[:-4])
    if o is None:return 'otra lectura'
    if absorbe3(o):return 'absorbe +3 (teorema de ellos)'
    k=0
    while k<len(o) and o[k]=='1':k+=1
    r=o[k:];j=0
    while r and r[-1]=='M':r=r[:-1];j+=1
    if r and r[-1]=='0' and k>=4*(r.count('M')+j)+2:return 'NO absorbe, digito 0: teorema nuestro'
    return 'NO CUBIERTO (bajo %s, k=%d, t=%d)'%(r[-1:] or 'cima',k,(r.count('M')+j)) 
c=collections.Counter()
for l in open(sys.argv[1]):
    f=l.split()
    if len(f)==3:c[re.sub(r'k=.*','',clase(f[1]))]+=1
for k,v in c.most_common():print(v,k)
d=collections.Counter()
for l in open(sys.argv[1]):
    f=l.split()
    if len(f)==3:
        o=rows(f[1][:-4])
        if o is None:d['otra lectura']+=1;continue
        while o and o[-1]=='M':o=o[:-1]
        d['digito bajo '+(o[-1] if o else 'ninguno')]+=1
print('   ',dict(d))
