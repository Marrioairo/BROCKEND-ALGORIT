#!/usr/bin/env python3
"""Hooks de la fábrica. Solo biblioteca estándar.

  inicio   (SessionStart)  inyecta el protocolo y las lecciones del proyecto
  guardia  (PreToolUse)    pide confirmación humana en acciones peligrosas
  puerta   (Stop)          ejecuta las verificaciones si el código cambió

Un error interno nunca bloquea al agente: se avisa y se deja pasar.
"""
import fnmatch
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RAIZ_PLUGIN = Path(__file__).resolve().parent.parent
MAX_LECCIONES = 4000  # caracteres: las lecciones se pagan en cada sesión
MAX_TRABAJO = 6000
MAX_SALIDA = 4000
MAX_INTENTOS = 3
TIEMPO_MAX = 300
TIEMPO_TOPE = 840  # por debajo del timeout del hook (900 s)


# --- utilidades -------------------------------------------------------------

def git(cwd, *args, env=None):
    r = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def raiz_proyecto(entrada):
    cwd = os.environ.get("CLAUDE_PROJECT_DIR") or entrada.get("cwd") or os.getcwd()
    return Path(git(cwd, "rev-parse", "--show-toplevel") or cwd)


def huella(raiz):
    """Hash del contenido del árbol (con archivos nuevos, sin los ignorados).

    Hacer commit no la cambia. Usa índice y objetos temporales para no tocar
    el índice del usuario ni dejar basura en su repositorio.
    """
    indice = git(raiz, "rev-parse", "--path-format=absolute", "--git-path", "index")
    objetos = git(raiz, "rev-parse", "--path-format=absolute", "--git-path", "objects")
    if not indice or not objetos:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        if os.path.exists(indice):
            shutil.copy2(indice, f"{tmp}/index")
        os.mkdir(f"{tmp}/objects")
        env = {**os.environ, "GIT_INDEX_FILE": f"{tmp}/index",
               "GIT_OBJECT_DIRECTORY": f"{tmp}/objects",
               "GIT_ALTERNATE_OBJECT_DIRECTORIES": objetos}
        if git(raiz, "add", "-A", env=env) is None:
            return None
        return git(raiz, "write-tree", env=env)


def archivo_estado(raiz, sesion):
    carpeta = Path(git(raiz, "rev-parse", "--path-format=absolute", "--git-path", "fabrica"))
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta / (re.sub(r"[^\w-]", "_", sesion or "sin-sesion") + ".json")


def leer_json(ruta):
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(datos, dict):
        raise ValueError(f"{ruta} debe contener un objeto JSON")
    return datos


# --- SessionStart -----------------------------------------------------------

def inicio(entrada):
    raiz = raiz_proyecto(entrada)
    partes = [(RAIZ_PLUGIN / "protocolos/nucleo.md").read_text(encoding="utf-8").strip()]

    lecciones = raiz / ".fabrica/lecciones.md"
    if lecciones.is_file():
        texto = lecciones.read_text(encoding="utf-8").strip()
        if len(texto) > MAX_LECCIONES:
            texto = "[…recortado: el archivo es largo, conviene podarlo]\n" + texto[-MAX_LECCIONES:]
        partes.append("## Lecciones de este proyecto\n\n" + texto)

    rama = git(raiz, "branch", "--show-current")
    if rama:
        relativa = f".fabrica/trabajo/{re.sub(r'[^A-Za-z0-9._-]', '-', rama)}.md"
        if (raiz / relativa).is_file():
            texto = (raiz / relativa).read_text(encoding="utf-8").strip()
            if len(texto) > MAX_TRABAJO:
                texto = texto[:MAX_TRABAJO] + "\n[…recortado: lee el archivo completo]"
            partes.append(f"## Trabajo en curso (`{relativa}`)\n\nContrástalo con el código y git "
                          f"antes de continuar; puede estar desactualizado.\n\n{texto}")

    if not (raiz / ".fabrica/config.json").is_file():
        partes.append("Este proyecto no tiene `.fabrica/config.json`: la puerta de calidad está "
                      "inactiva. Si vas a desarrollar aquí, sugiere una vez `/fabrica:iniciar`.")

    # Punto de partida: lo que ya estaba cambiado no cuenta como trabajo del agente.
    try:
        actual = huella(raiz)
        if actual:
            ruta = archivo_estado(raiz, entrada.get("session_id"))
            if not ruta.exists():
                ruta.write_text(json.dumps({"verde": actual, "base": git(raiz, "rev-parse", "HEAD")}))
    except OSError:
        pass

    return {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                   "additionalContext": "\n\n".join(partes)}}


# --- PreToolUse -------------------------------------------------------------

def segmentos(comando):
    """Divide una línea de shell en comandos simples, respetando comillas."""
    lector = shlex.shlex(comando.replace("\\\n", " ").replace("\n", " ; "),
                         posix=True, punctuation_chars=True)
    lector.whitespace_split = True
    actual = []
    for t in lector:
        if t and set(t) <= set("();<>|&"):
            if actual:
                yield actual
            actual = []
        else:
            actual.append(t)
    if actual:
        yield actual


def riesgo_git(palabras):
    while palabras and re.match(r"^\w+=", palabras[0]):
        palabras = palabras[1:]
    if not palabras or os.path.basename(palabras[0]) != "git":
        return None
    args = palabras[1:]
    while args and args[0].startswith("-"):  # opciones globales: -C ruta, -c clave=valor…
        args = args[2:] if args[0] in ("-C", "-c", "--git-dir", "--work-tree") else args[1:]
    if not args:
        return None
    sub, resto = args[0], args[1:]
    cortas = "".join(a[1:] for a in resto if re.match(r"^-[A-Za-z]+$", a))
    if sub == "push" and ("--force" in resto or "f" in cortas
                          or any(a.startswith("+") for a in resto)):
        return "push forzado: puede borrar trabajo remoto"
    if sub in ("commit", "push", "merge") and (
            "--no-verify" in resto or (sub == "commit" and "-n" in resto)):
        return "se salta los hooks de git del proyecto"
    if sub == "reset" and "--hard" in resto:
        return "reset --hard descarta cambios sin guardar"
    if sub == "clean" and ("f" in cortas or "--force" in resto) and "n" not in cortas:
        return "git clean borra archivos que git no puede recuperar"
    if (sub == "checkout" and "." in resto) or (
            sub == "restore" and "." in resto and "--staged" not in resto):
        return "descarta todos los cambios sin guardar"
    return None


def guardia(entrada):
    datos = entrada.get("tool_input") or {}
    motivo = None
    if entrada.get("tool_name") == "Bash":
        try:
            motivo = next(filter(None, map(riesgo_git, segmentos(datos.get("command", "")))), None)
        except ValueError:  # comillas que shlex no entiende
            pass
    elif datos.get("file_path"):
        config = (raiz_proyecto(entrada) / ".fabrica/config.json").resolve()
        if config.is_file() and Path(datos["file_path"]).resolve() == config:
            motivo = "cambia las verificaciones que controlan la calidad de este proyecto"
    if motivo:
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                       "permissionDecision": "ask",
                                       "permissionDecisionReason": f"Fábrica: {motivo}."}}


# --- Stop -------------------------------------------------------------------

def ejecutar(comando, raiz, limite):
    """Devuelve (ok, salida). Al vencer el tiempo mata todo el grupo de procesos."""
    with tempfile.TemporaryFile() as f:
        p = subprocess.Popen(comando, shell=True, cwd=raiz, stdin=subprocess.DEVNULL,
                             stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            codigo, nota = p.wait(timeout=limite), ""
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            codigo, nota = 1, f"\n[cortado: superó {limite} s]"
        f.seek(0)
        return codigo == 0, f.read().decode("utf-8", "replace")[-MAX_SALIDA:] + nota


def codigo_sin_pruebas(raiz, base, tdd):
    """Archivos de código cambiados desde la base si no cambió ninguna prueba."""
    cambiados = (git(raiz, "diff", "-z", "--name-only", "--diff-filter=AM", base) or "").split("\0")
    nuevos = (git(raiz, "ls-files", "-z", "--others", "--exclude-standard") or "").split("\0")

    def coincide(ruta, clave):
        return any(fnmatch.fnmatch(ruta, patron) for patron in tdd.get(clave, []))

    rutas = [r for r in cambiados + nuevos if r]
    if any(coincide(r, "pruebas") for r in rutas):
        return []
    codigo = [r for r in rutas if coincide(r, "codigo")]
    if codigo and tdd.get("marcas"):  # pruebas dentro del propio archivo, como en Rust
        diff = git(raiz, "diff", "-U0", "--no-color", "--no-ext-diff", base, "--", *codigo) or ""
        agregadas = [l for l in diff.splitlines() if l.startswith("+")]
        agregadas += [(raiz / r).read_text(encoding="utf-8", errors="replace")
                      for r in codigo if r in nuevos]
        if any(m in l for m in tdd["marcas"] for l in agregadas):
            return []
    return codigo


def puerta(entrada):
    raiz = raiz_proyecto(entrada)
    config = leer_json(raiz / ".fabrica/config.json")
    verificar = config.get("verificar") or {}
    if not verificar:
        return None
    antes = huella(raiz)
    if not antes:
        return None

    ruta = archivo_estado(raiz, entrada.get("session_id"))
    estado = leer_json(ruta)
    if antes == estado.get("verde") or (
            not estado and antes == git(raiz, "rev-parse", "HEAD^{tree}")):
        return None  # nada nuevo desde la última vez que estuvo bien
    if antes == estado.get("avisado"):
        return {"systemMessage": "Fábrica: las verificaciones siguen en rojo (sin cambios desde el último aviso)."}

    fin = time.monotonic() + min(config.get("tiempo_max", TIEMPO_MAX), TIEMPO_TOPE)
    fallos = []
    for nombre, comando in verificar.items():
        ok, salida = ejecutar(comando, raiz, max(1, round(fin - time.monotonic())))
        if not ok:
            fallos.append(f"### {nombre}: `{comando}`\n{salida.strip()}")

    if not fallos:
        # Se recalcula: una verificación puede generar archivos o formatear.
        base = estado.get("base")
        nuevo = {"verde": huella(raiz), "base": base, "tdd_avisado": estado.get("tdd_avisado", False)}
        sin_pruebas = []
        if config.get("tdd") and base and not nuevo["tdd_avisado"]:
            sin_pruebas = codigo_sin_pruebas(raiz, base, config["tdd"])
            nuevo["tdd_avisado"] = bool(sin_pruebas)
        ruta.write_text(json.dumps(nuevo))
        if sin_pruebas:
            return {"decision": "block", "reason": (
                "Las verificaciones pasan, pero cambió código y ninguna prueba: "
                + ", ".join(sin_pruebas[:10]) + ". Si cambió el comportamiento, añade una prueba "
                "que falle sin tu cambio (fabrica:tdd). Si no hace falta, por ejemplo en un refactor "
                "ya cubierto, o el usuario pidió no hacerlo, dilo en una frase y termina.")}
        return {"systemMessage": f"Fábrica: verificaciones en verde ({', '.join(verificar)})."}

    intento = estado.get("intentos", 0) + 1 if entrada.get("stop_hook_active") else 1
    sin_avance = intento > 1 and antes == estado.get("rojo")
    nuevo = {**estado, "rojo": antes, "intentos": intento}
    if sin_avance or intento > config.get("max_intentos", MAX_INTENTOS):
        nuevo["avisado"] = antes
        ruta.write_text(json.dumps(nuevo))
        nombres = ", ".join(f.split(":", 1)[0].removeprefix("### ") for f in fallos)
        return {"systemMessage": f"Fábrica: el trabajo termina EN ROJO. Fallan: {nombres}."}

    ruta.write_text(json.dumps(nuevo))
    return {"decision": "block", "reason": (
        "La puerta de calidad falló. Corrige la causa raíz; no desactives, borres ni debilites "
        "pruebas o verificaciones para pasar. Si el fallo ya existía o necesitas una decisión "
        "del usuario, no fuerces un arreglo: explica qué falla y por qué, y termina.\n\n"
        + "\n\n".join(fallos))}


def principal():
    accion = {"inicio": inicio, "guardia": guardia, "puerta": puerta}[sys.argv[1]]
    try:
        salida = accion(json.load(sys.stdin))
    except Exception as e:
        salida = {"systemMessage": f"Fábrica: error interno en '{sys.argv[1]}', control omitido: {e!r}"}
    if salida:
        print(json.dumps(salida, ensure_ascii=False))


if __name__ == "__main__":
    principal()
