#!/usr/bin/env python3
"""Crea un proyecto web a partir de la plantilla de la fábrica.

  nuevo.py NOMBRE CARPETA

La carpeta no debe existir. El proyecto queda en la rama `main` con un primer commit.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

PLANTILLAS = Path(__file__).resolve().parent.parent / "plantillas"
GENERADO = shutil.ignore_patterns("node_modules", "dist", ".wrangler")
AQUI = """
## En este proyecto
- `features/` es la especificación y manda sobre el código. No cambies un escenario, un paso, una regla ni una herramienta en el mismo cambio que el código: la auditoría usa los de la rama principal y falla.
- Capas: `src/dominio` y `src/aplicacion` no conocen la red ni Cloudflare; eso va en `src/adaptadores`.
- Antes de entregar: `npm run todo`.
"""


def principal(nombre, carpeta):
    destino = Path(carpeta)
    if not re.fullmatch(r"[a-z](?:[a-z0-9-]{0,38}[a-z0-9])?", nombre):
        sys.exit("El nombre lleva minúsculas, cifras y guiones, empieza por letra y tiene 40 caracteres como mucho")
    if destino.exists():
        sys.exit(f"{destino} ya existe: no se cambió nada")
    shutil.copytree(PLANTILLAS / "proyecto-web", destino, ignore=GENERADO)
    reglas = (PLANTILLAS / "AGENTS.md").read_text(encoding="utf-8")
    (destino / "AGENTS.md").write_text(reglas + AQUI, encoding="utf-8")
    for archivo in ("package.json", "package-lock.json", "wrangler.json"):
        texto = (destino / archivo).read_text(encoding="utf-8")
        (destino / archivo).write_text(texto.replace('"name": "proyecto-web"', f'"name": "{nombre}"'), encoding="utf-8")
    for orden in (["init", "-q"], ["symbolic-ref", "HEAD", "refs/heads/main"], ["add", "-A"],
                  ["commit", "-q", "-m", "Proyecto creado con la plantilla de la fábrica"]):
        if subprocess.run(["git", *orden], cwd=destino).returncode:
            sys.exit(f"El proyecto está en {destino}, pero falló `git {orden[0]}`")
    print(f"Creado {destino}. Siguiente: npm ci && npm run todo")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    principal(*sys.argv[1:])
