"""ctl_trio.py (MAR, TecNM): control con el simulador directo (celda a celda) de la pieza (A).
Corre un registro E desde cintas concretas y dice si para dentro de ese registro o llega al siguiente registro E."""
import sys, re, random
G = '1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---'.split('_')
def cinta(s):
    out = ''
    for t in s.split():
        m = re.fullmatch(r'<(\d+)>', t)
        out += '10' * int(m.group(1)) if m else ('01100' if t == 'S' else t)
    return out
def registro(s, maxp=10**7):
    w = cinta(s) + '1'; c = {i: int(x) for i, x in enumerate(w)}; h = len(w); q = 4; p = 0
    while p < maxp:
        x = c.get(h, 0); t = G[q][3 * x:3 * x + 3]
        if t[0] == '-': return 'PARA', p
        c[h] = int(t[0]); h += 1 if t[1] == 'R' else -1; q = ord(t[2]) - 65; p += 1
        if q == 4 and c.get(h, 0) == 0 and h > max(k for k in c if c[k]) and c.get(h - 1) == 1: return 'REGISTRO', p
    return 'LIMITE', p
random.seed(1)
def zona(): return ' '.join(f'S <{random.randint(2, 30)}>' for _ in range(random.randint(1, 4)))
def izq(): return ' '.join(f'<{random.randint(2, 30)}> {random.choice(["S", "S", "0", "1"])}' for _ in range(random.randint(0, 4)))
res = {}
for _ in range(400):
    k = random.randint(2, 12)
    casos = {
        'dos_copias': f'<3> S {izq()} <{k}> 0 1 1 1 <1> 0 <{random.randint(0, 30)}> {zona()}',
        'una_copia_S': f'<3> S {izq()} <5> S <1> 0 1 1 1 <1> 0 <{random.randint(0, 30)}> {zona()}',
        'borde': f'<1> 0 1 1 1 <1> 0 <{random.randint(0, 30)}> {zona()}',
        'tras0': f'<3> S {izq()} <{k}> 0 <1> 0 1 1 1 <1> 0 <{random.randint(0, 30)}> {zona()}',
        'tras1': f'<3> S {izq()} <{k}> 1 <1> 0 1 1 1 <1> 0 <{random.randint(0, 30)}> {zona()}',
    }
    for nom, s in casos.items():
        r, p = registro(s); res.setdefault(nom, {}).setdefault(r, []).append(s)
for nom, d in res.items(): print(nom, {r: len(v) for r, v in d.items()}, '| ej:', next(iter(d.values()))[0][:90])
ESPERA = {'dos_copias': 'REGISTRO', 'una_copia_S': 'PARA', 'borde': 'PARA', 'tras0': 'REGISTRO', 'tras1': 'REGISTRO'}
mal = [n for n, r in ESPERA.items() if set(res[n]) != {r}]
print('CONTROL TRIO OK' if not mal else f'CONTROL TRIO FALLA en {mal}')
sys.exit(1 if mal else 0)
