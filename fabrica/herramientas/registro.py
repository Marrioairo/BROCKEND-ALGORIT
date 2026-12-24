#!/usr/bin/env python3
"""Resume por día lo que los controles detectaron en un proyecto.

  registro.py RUTA

Los eventos los anota el hook en .git/fabrica/registro.jsonl: son de esta copia
del repositorio y no se suben. Pega el resumen en docs/registro.md al entregar.
"""
import json
import subprocess
import sys
from collections import Counter

EVENTOS = ["pruebas en rojo", "termina en rojo", "revision exigida", "revision hecha", "termina sin revision"]


def principal(ruta="."):
    r = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                       cwd=ruta, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{ruta} no es un repositorio git")
    try:
        with open(r.stdout.rstrip("\n") + "/fabrica/registro.jsonl", encoding="utf-8") as f:
            cuenta = Counter((e["dia"], e["evento"]) for e in map(json.loads, f))
    except FileNotFoundError:
        print("Sin registro todavía en esta copia.")
        return
    print("| Día |", " | ".join(EVENTOS), "|")
    print("|---" * (len(EVENTOS) + 1) + "|")
    for dia in sorted({d for d, _ in cuenta}):
        print(f"| {dia} |", " | ".join(str(cuenta[dia, e]) for e in EVENTOS), "|")


if __name__ == "__main__":
    principal(*sys.argv[1:2])
