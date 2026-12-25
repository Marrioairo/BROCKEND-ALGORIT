"""Respuestas F/C, fase b: tras F_b/C_b y el token del contador, la cabeza vuelve a la cadena re-tipada X1.
Se prueba cada fila de cabeza posible (tipo 2: t15..t18) con la cola en protocolo Q2 (hasta 59 llamadas)."""
from gen_nace import *
conts={'F41 (token 1)':'0101010','F42 (token 2)':'0101000','F4x (token x)':'01010010','F4f (contador vacio)':'0101'+'0'*13}
for nom,izq in (('t16 false','001'),('t16 true / t18','101'),('t15','1101'),('t17 false','0001'),('t17 true','0101')):
  for k,d in conts.items():
    try:
      r=teo('x',izq,d,'C',fr,[('Q2',f'h{i}',f'X{i}') for i in range(1,60)],' '.join(['L']+[f'X{i}' for i in range(1,60)]),'')
      print(f'{nom:16} {k:22} llamadas {r[1][0]:4} izquierda {r[1][1]:13} estado {r[1][3]}')
    except Fallo as e: print(f'{nom:16} {k:22} -- {e}')
