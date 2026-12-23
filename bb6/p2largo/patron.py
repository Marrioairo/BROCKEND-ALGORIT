import collections,itertools,re,gzip
exec(open('sep.py').read().split("c=collections")[0])
W={'0':'1000','1':'1010','M':'110'}
bad='BEF'
for j in range(0,6):
  c=collections.Counter();ex=[]
  for n in range(0,8 if j<4 else 6):
    for rows in itertools.product('01M',repeat=n):
      s=''.join(rows)+'0'+'M'*j;r,m=exc('10'+''.join(W[x] for x in s)+'1101')
      b=r in bad or r=='HALT' or r=='?';c[('fuera' if m<0 else 'dentro',r)]+=1
      if b:ex.append(s)
  print('j',j,dict(c),'malas',len(ex),ex[:8])
R='/home/user/fractal-geometry-explorer/busy-beaver-explorer/holdouts/1RB0LD_0LC0RE_1LA0RD_0RB0LD_1RC1RF_1RA---/py/blockjump/results/'
c=collections.Counter()
for l in gzip.open(R+'p2full_6.7e1251.txt.gz','rt'):
    m=re.search(r'ctx=([01]+)\|',l)
    if m and m.group(1).endswith('1101'):
        w=m.group(1).lstrip('0')[:-4];j=0
        while w.endswith('110'):w=w[:-3];j+=1
        full=re.fullmatch(r'10(1000|1010|110)*',w) is not None
        c[(j,w[-4:],'cadena completa' if full else 'otra lectura')]+=1
for k,v in sorted(c.items()):print(k,v)
# modelo general: patron de los P2
c=collections.Counter()
for l in open('pl.txt'):
    n,w=l.split();w=w[:-4];j=0
    while w.endswith('110'):w=w[:-3];j+=1
    full=re.fullmatch(r'10(1000|1010|110)*',w) is not None
    c[(j,w[-4:],full,exc(w+'110'*j+'1101')[0])]+=int(n)
print('modelo');
for k,v in c.most_common(25):print(k,v)
