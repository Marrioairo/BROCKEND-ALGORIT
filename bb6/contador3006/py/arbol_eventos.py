"""arbol_eventos.py (MAR, TecNM): arbol de eventos de la 3006 en la llegada de la senal a un defecto activo 0.
Inicio: '[L] <ventana> 0 A> 1 (10)^Y 1 R'.  Ventana = fichas de izquierda a derecha: S, 0, 1 (separadores),
E (borde: cinta en blanco), b0, b1, bN (bloque (10)^N+2 simbolico).  Se refina la ventana hacia la izquierda cuando la
cabeza toca L en un estado no estandar; se parte Y en 0, 1, Y+2 cuando hace falta.
Hojas: TERMINA (D vuelve a R), ENTRA (senal estandar 'L A> 1 ...': sigue al defecto anterior), PARA.
Con --entra tambien refina las hojas ENTRA.
uso: python3 -I arbol_eventos.py /ruta/extraida PROFUNDIDAD [--entra]   (la ruta con tools/py/bbtools)
"""
import sys, re
import os
sys.path.insert(0, os.path.join(sys.argv[1], 'tools/py'))
from bbtools import symtm
from bbtools.machine import Machine
M = Machine.parse('1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---')
SEP = {'S': '0 1 1 0 0', '0': '0', '1': '1'}
def texto(vent):
    out = []
    for f in vent:
        if f == 'E': out.append('0^inf')
        elif f == 'b0': pass
        elif f == 'b1': out.append('1 0')
        elif f[0] == 'b': out.append(f'(10)^{f[1:]}+2')
        else: out.append(SEP[f])
    return ' '.join(out)
def es_L(t): return isinstance(t, symtm.Ctx) and t.name == 'L'
def corre(vent, Y):
    y, r = Y
    s = ('' if vent[0] == 'E' else 'L ') + texto(vent) + f" 0 A> 1 {y} 1 {r}"
    cfg = symtm.Config.parse(s)
    try:
        fin = symtm.run(M, cfg, lambda c: c.state == 0 and len(c.left) == 1 and es_L(c.left[0]) and c.right and c.right[0] == 1
                        and not c.steps.is_zero(), max_moves=50000)
        return 'ENTRA', fin
    except symtm.Halted: return 'PARA', cfg
    except symtm.TouchContext:
        if cfg.right and isinstance(cfg.right[0], symtm.Ctx): return ('TERMINA' if cfg.state == 3 else 'R?' + 'ABCDEF'[cfg.state]), cfg
        return 'IZQ', cfg
    except symtm.NeedSplit as e: return 'SPLIT', str(e)
    except RuntimeError: return 'LARGO', cfg
    except Exception as e: return 'ERR ' + type(e).__name__, str(e)
# zona de 2 o mas bloques: Y = y+2 y R generico; zona de un bloque: Y = z y R en blanco (se parte en 0, 1, z+2)
YS = [('(10)^Y+2', 'R'), ('(10)^Y', '0^inf'), ('', '0^inf'), ('10', '0^inf'), ('(10)^Y+2', '0^inf')]
def hijos(vent, k):
    if vent[0] == 'E': return []
    if vent[0][0] == 'b': return [[x] + vent for x in ('S', '0', '1', 'E')]
    return [[b] + vent for b in ('b0', 'b1', f'bn{k}')]
def explora(prof, raiz=None):
    hojas = []; pila = [(v, yi) for v in (raiz or [['b0'], ['b1'], ['bx']]) for yi in YI]
    while pila:
        v, yi = pila.pop()
        r, cfg = corre(v, YS[yi])
        if r == 'SPLIT' and yi == 1 and 'Y' in cfg:
            pila.extend((v, j) for j in (2, 3, 4)); continue
        if (r == 'IZQ' or (r == 'ENTRA' and SIGUE)) and len(v) < prof:
            pila.extend((h, yi) for h in hijos(v, len(v))); continue
        if r == 'TERMINA' and not (len(cfg.right) == 1 and (isinstance(cfg.right[0], (symtm.Ctx, symtm.Blank)))): r = 'TERMINA?'
        hojas.append((r, v, YS[yi], cfg))
    return hojas
YI = (0,)
SIGUE = '--entra' in sys.argv
if __name__ == '__main__':
    from collections import Counter
    h = explora(int(sys.argv[2]))
    print(Counter(r for r, *_ in h))
    for r, v, y, cfg in h:
        if r in ('PARA', 'R?', 'LARGO') or r.startswith('ERR') or r.startswith('R?'): print(r, ' '.join(v), '|', str(cfg)[:150])
