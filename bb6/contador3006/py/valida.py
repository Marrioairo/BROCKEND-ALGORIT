#!/usr/bin/env python3
"""valida.py — controles del motor macro contra el simulador directo.
uso: valida.py registros BIN PASOS     cada registro de la corrida real, celda a celda
     valida.py azar BIN SEMILLA...     100 arranques al azar por semilla, 90 registros cada uno
     valida.py paradas BIN ARCHIVO     cada cinta del archivo para en el simulador directo"""
import re
import subprocess
import sys

M = '1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---'


def celdas(c):
    return re.sub(r'<(\d+)>', lambda m: '10' * int(m.group(1)), c).replace('S', '01100')


def corre(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout.split('\n')


def registros(b, pasos):
    reales = [l.split() for l in corre(b + '/sim', M, pasos) if l and l[0].isdigit()]
    reales = [celdas(r[2][:-5]) for r in reales if int(r[0]) >= 431]
    p = subprocess.Popen([b + '/macro', 'ver', str(len(reales) + 9)], stdout=subprocess.PIPE, text=True)
    ig = sum(1 for r, m in zip(reales, p.stdout) if r.lstrip('0') == m.strip().lstrip('0'))
    p.kill()
    print('registros reales %d, iguales %d' % (len(reales), ig))
    return ig == len(reales) > 100


def azar(b, semillas):
    bien = mal = reg = 0
    for sem in semillas:
        o = corre(b + '/macro', 'h1', sem, '100', '6', '9', '90', 'ver'); i = 0
        while not o[i].startswith('#'):
            ini = o[i].strip(); i += 1; c = []
            while not o[i].startswith('--'):
                c.append(o[i]); i += 1
            i += 1
            r = [l.split()[1] for l in corre(b + '/busca', 'reg', ini, str(len(c))) if l and l[0].isdigit()]
            if len(r) == len(c) and all(x.strip('0') == y.strip('0') for x, y in zip(c, r)):
                bien += 1; reg += len(c)
            else:
                mal += 1; print('DISTINTO', ini)
    print('arranques iguales %d, distintos %d, registros %d' % (bien, mal, reg))
    return mal == 0 and bien > 0


def paradas(b, f):
    ok = n = 0
    for ini in open(f):
        n += 1; u = corre(b + '/busca', 'reg', ini.strip(), '5000')
        u = [l for l in u if l][-1]; ok += u.startswith('HALT'); print(u[:30], '|', ini.strip())
    print('paran %d de %d' % (ok, n))
    return ok == n > 0


if __name__ == '__main__':
    modo, b = sys.argv[1:3]
    r = registros(b, sys.argv[3]) if modo == 'registros' else azar(b, sys.argv[3:]) if modo == 'azar' else paradas(b, sys.argv[3])
    sys.exit(0 if r else 1)
