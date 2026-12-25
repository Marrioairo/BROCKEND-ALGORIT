"""renombra.py: comprueba que la gemela 75404 es la tabla de 3006 con los estados renombrados."""
A = "1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---"
G = "1RB1RF_1RC0RE_1LD0RB_1RE0LC_1RA0LE_0RC---"
m = dict(zip("ABCDEF", "DEABCF"))  # estado de 3006 -> estado de la gemela

def tabla(t):
    return {(q, s): t.split('_')[i][3 * s:3 * s + 3] for i, q in enumerate("ABCDEF") for s in (0, 1)}

ta, tg = tabla(A), tabla(G)
for (q, s), r in ta.items():
    r2 = r if r == "---" else r[:2] + m[r[2]]
    assert tg[(m[q], s)] == r2, (q, s, r, tg[(m[q], s)])
assert len(set(m.values())) == 6
print("misma tabla: 3006 = gemela arrancada en", m["A"])
# control negativo: otro renombrado tiene que fallar
m2 = dict(zip("ABCDEF", "EDABCF"))
try:
    for (q, s), r in ta.items():
        assert tg[(m2[q], s)] == (r if r == "---" else r[:2] + m2[r[2]])
    print("CONTROL NEGATIVO FALLA")
except AssertionError:
    print("control negativo ok")
