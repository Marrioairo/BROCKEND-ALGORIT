#!/usr/bin/env python3
"""Exporta la fábrica a la carpeta de un proyecto.

  preparar.py RUTA [--perfil rust|go|cobol|node|python]... [--autonomo] [--publico] [--revision]

Detecta las tecnologías, crea .fabrica/config.json y añade a
.claude/settings.json el plugin y los permisos de compilación y pruebas.
Nunca sobrescribe una configuración que ya exista.
"""
import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path

SENSIBLE = ("auth", "login", "passw", "secret", "token", "crypt", "permis")
TIENDA = {"source": {"source": "github", "repo": "Marrioairo/BROCKEND-ALGORIT"}}
IGNORAR = {".git", "node_modules", "target", "vendor", ".venv", "venv"}


def archivos(raiz, *extensiones):
    return sorted(p.relative_to(raiz) for p in raiz.rglob("*")
                  if p.suffix.lower() in extensiones and p.is_file()
                  and not IGNORAR & set(p.relative_to(raiz).parts))


def leer(ruta):
    return ruta.read_text(encoding="utf-8", errors="replace") if ruta.is_file() else ""


def rust(raiz):
    return {
        "verificar": {"formato": "cargo fmt --all --check",
                      "lint": "cargo clippy -q --workspace --all-targets -- -D warnings",
                      "pruebas": "cargo test -q --workspace"},
        "codigo": ["*.rs"], "pruebas": ["tests/*", "*/tests/*"], "marcas": ["#[test]"],
        "permisos": ["cargo build", "cargo check", "cargo test", "cargo clippy", "cargo fmt"]}


def go(raiz):
    return {
        "verificar": {"formato": 'mal=$(gofmt -l .) && echo "$mal" && test -z "$mal"',
                      "lint": "go vet ./...", "pruebas": "go test ./..."},
        "codigo": ["*.go"], "pruebas": ["*_test.go"],
        "permisos": ["go build", "go test", "go vet", "gofmt"]}


def cobol(raiz):
    carpetas = {str(p.parent) for p in archivos(raiz, ".cpy")}
    copias = " ".join("-I " + shlex.quote(c) for c in sorted(carpetas | {"."}))
    return {
        "verificar": {"sintaxis": "find . -type f \\( -iname '*.cbl' -o -iname '*.cob' \\) "
                                  f"-exec cobc -fsyntax-only {copias} {{}} +"},
        "codigo": ["*.cbl", "*.cob", "*.cpy", "*.CBL", "*.COB", "*.CPY"],
        "pruebas": ["pruebas/*", "tests/*", "test/*"], "permisos": ["cobc"]}


def node(raiz):
    scripts = json.loads(leer(raiz / "package.json") or "{}").get("scripts", {})
    utiles = [s for s in ("lint", "typecheck", "test")
              if s in scripts and "no test specified" not in scripts[s]]
    return {
        "verificar": {s: f"npm run -s {s}" for s in utiles},
        "codigo": ["src/*"], "pruebas": ["test/*", "tests/*", "*.test.*", "*.spec.*"],
        "permisos": [f"npm run {s}" for s in utiles] + [f"npm run -s {s}" for s in utiles]}


def python(raiz):
    configuracion = leer(raiz / "pyproject.toml") + leer(raiz / "pytest.ini") + leer(raiz / "requirements-dev.txt")
    comando = "python3 -m pytest -q" if "pytest" in configuracion else "python3 -m unittest"
    return {
        "verificar": {"pruebas": comando},
        "codigo": ["*.py"], "pruebas": ["test/*", "tests/*", "*/tests/*", "test_*.py", "*/test_*.py"],
        "permisos": [comando]}


PERFILES = {"rust": rust, "go": go, "cobol": cobol, "node": node, "python": python}


def detectar(raiz):
    señales = {"rust": "Cargo.toml", "go": "go.mod", "node": "package.json", "python": "pyproject.toml"}
    perfiles = [p for p, archivo in señales.items() if (raiz / archivo).is_file()]
    return perfiles + (["cobol"] if archivos(raiz, ".cbl", ".cob") else [])


def crear_config(raiz, perfiles):
    config = {"verificar": {}, "tdd": {"codigo": [], "pruebas": [], "marcas": []}, "tiempo_max": 300}
    for nombre in perfiles:
        datos = PERFILES[nombre](raiz)
        config["verificar"].update({f"{nombre}-{k}": v for k, v in datos["verificar"].items()})
        for clave in config["tdd"]:
            nuevos = [v for v in datos.get(clave, []) if v not in config["tdd"][clave]]
            config["tdd"][clave] += nuevos
    # Punto de partida por nombre de archivo o carpeta; los programas COBOL no lo delatan en el nombre.
    config["sensible"] = [p.replace("*", f"*{palabra}*", 1) for n in perfiles if n != "cobol"
                          for p in PERFILES[n](raiz)["codigo"] for palabra in SENSIBLE]
    return config


def ajustes(actuales, permisos, autonomo):
    actuales.setdefault("extraKnownMarketplaces", {}).setdefault("brockend", TIENDA)
    actuales.setdefault("enabledPlugins", {}).setdefault("fabrica@brockend", True)
    permisos_actuales = actuales.setdefault("permissions", {})
    permitir = permisos_actuales.setdefault("allow", [])
    permitir += [p for p in (f"Bash({c}:*)" for c in permisos) if p not in permitir]
    if autonomo:
        permisos_actuales.setdefault("defaultMode", "acceptEdits")
    return actuales


def escribir(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def principal():
    args = argparse.ArgumentParser(description="Exporta la fábrica a un proyecto.")
    args.add_argument("ruta", type=Path)
    args.add_argument("--perfil", action="append", choices=PERFILES)
    args.add_argument("--autonomo", action="store_true",
                      help="acepta ediciones de archivos sin preguntar")
    args.add_argument("--publico", action="store_true",
                      help="repositorio público: pregunta antes de cada push")
    args.add_argument("--revision", action="store_true",
                      help="proyecto de otro equipo: solo revisar, sin editar ni compilar")
    op = args.parse_args()
    raiz = op.ruta.resolve()
    if not raiz.is_dir():
        sys.exit(f"No existe la carpeta {raiz}")
    git = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=raiz, capture_output=True, text=True)
    if git.returncode == 0 and Path(git.stdout.rstrip("\n")).resolve() != raiz:
        sys.exit(f"{raiz} es una carpeta del repositorio {git.stdout.strip()}, y los controles solo leen la "
                 "configuración de la raíz. No se cambió nada: prepara la raíz e indica --perfil.")
    perfiles = op.perfil or detectar(raiz)
    if not perfiles and not op.revision:
        sys.exit("No reconozco la tecnología. Indica --perfil: " + ", ".join(PERFILES))

    # Se lee todo antes de escribir: un JSON inválido no debe dejar el proyecto a medias.
    ruta_ajustes = raiz / ".claude/settings.json"
    try:
        actuales = json.loads(leer(ruta_ajustes) or "{}")
        config = crear_config(raiz, perfiles)
        json.loads(leer(raiz / ".fabrica/config.json") or "{}")
    except json.JSONDecodeError as e:
        sys.exit(f"JSON inválido en el proyecto, no se cambió nada: {e}")

    if op.revision:
        config = {"modo": "revision"}
    if op.publico:
        config["publico"] = True

    print("Perfiles:", ", ".join(perfiles) or "ninguno")
    ruta_config = raiz / ".fabrica/config.json"
    if ruta_config.exists():
        print("Se conserva .fabrica/config.json existente")
        actual = json.loads(leer(ruta_config))
        for clave in ("modo", "publico"):
            if clave in config and actual.get(clave) != config[clave]:
                print(f'AVISO: añade a mano "{clave}": {json.dumps(config[clave])}')
    else:
        escribir(ruta_config, config)
        print("Creado .fabrica/config.json:", "modo revisión" if op.revision else ", ".join(config["verificar"]) or "SIN verificaciones")
    permisos = [] if op.revision else [c for p in perfiles for c in PERFILES[p](raiz)["permisos"]]
    escribir(ruta_ajustes, ajustes(actuales, permisos, op.autonomo))
    print("Actualizado .claude/settings.json")
    if git.returncode:
        print("AVISO: no es un repositorio git; la puerta de calidad necesita git")


if __name__ == "__main__":
    principal()
