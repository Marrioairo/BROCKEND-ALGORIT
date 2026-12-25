#!/usr/bin/env python3
"""catalogo.py — fase 1 (observación): reescrituras mínimas entre registros E consecutivos de 3006.

Entrada: salida de c/sim.c sin -e (PASOS OFFSET CINTA).  Definición en ESPECIFICACION.md, fase 1.
uso: python3 catalogo.py registros.txt [UMBRAL=8]
"""
import re
import sys
from collections import Counter, defaultdict

FICHA = re.compile(r'<(\d+)>|S|0|1')


def fichas(cinta, offset):
    """Lista de (inicio absoluto, ficha); ficha = int (bloque), 'S', '0' o '1'."""
    out, p = [], offset
    for m in FICHA.finditer(cinta):
        if m.group(1) is not None:
            n = int(m.group(1)); out.append((p, n)); p += 2 * n
        else:
            t = m.group(0); out.append((p, t)); p += 5 if t == 'S' else 1
    return out


def lee(path):
    for l in open(path):
        if not l[0].isdigit():
            continue
        st, off, cinta = l.split()
        assert cinta.endswith('1[E]0')
        yield int(st), fichas(cinta[:-5], int(off))


def ventana(a, b):
    i = 0
    while i < len(a) and i < len(b) and a[i] == b[i]:
        i += 1
    ta = [t for _, t in a[i:]]
    tb = [t for _, t in b[i:]]
    # sufijo común sin contar la última ficha
    j = 0
    while j < len(ta) - 1 and j < len(tb) - 1 and ta[-2 - j] == tb[-2 - j]:
        j += 1
    medio = j
    if medio:
        ta = ta[:len(ta) - 1 - medio] + ['…'] + ta[-1:]
        tb = tb[:len(tb) - 1 - medio] + ['…'] + tb[-1:]
    return ta, tb


def abstrae(ta, tb, umbral):
    nombres, vals = {}, []
    def nom(v):
        for k, (n, x) in enumerate(vals):
            if x == v:
                return n
        n = 'abcdefghijklmnop'[len(vals)]
        vals.append((n, v))
        return n
    def f(t, viejo):
        if isinstance(t, int):
            if t <= umbral:
                return '<%d>' % t
            if viejo:
                return '<%s>' % nom(t)
            mejor = min(vals, key=lambda nx: abs(nx[1] - t), default=None)
            if mejor and abs(mejor[1] - t) <= 12:
                d = t - mejor[1]
                return '<%s%+d>' % (mejor[0], d) if d else '<%s>' % mejor[0]
            return '<?%d>' % t
        return t
    A = ' '.join(f(t, True) for t in ta)
    B = ' '.join(f(t, False) for t in tb)
    return A + '  ->  ' + B


def main():
    path = sys.argv[1]
    umbral = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    cuenta, ejemplo = Counter(), {}
    previo = None
    n = 0
    for st, fs in lee(path):
        if previo is not None:
            ta, tb = ventana(previo[1], fs)
            r = abstrae(ta, tb, umbral)
            cuenta[r] += 1
            ejemplo.setdefault(r, previo[0])
            n += 1
        previo = (st, fs)
    print('# pares de registros: %d, reglas distintas: %d' % (n, len(cuenta)))
    for r, c in cuenta.most_common():
        print('%7d  %-12d %s' % (c, ejemplo[r], r))


if __name__ == '__main__':
    main()
