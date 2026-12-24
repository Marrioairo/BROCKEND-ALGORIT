#!/usr/bin/env python3
"""Hooks de la fábrica. Solo biblioteca estándar.

  inicio   (SessionStart)  inyecta el protocolo y las lecciones del proyecto
  guardia  (PreToolUse)    pide confirmación humana en acciones peligrosas, públicas o con coste
  puerta   (Stop)          ejecuta las verificaciones si el código cambió y exige
                           revisión independiente si cambió código sensible
  revision (SubagentStart, SubagentStop)  anota qué versión revisó el revisor

Un error interno nunca bloquea al agente: se avisa y se deja pasar.
"""
import fnmatch
import hashlib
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
REVISOR = "fabrica:revisor"
MAX_REVISADOS = 100
MODO_REVISION = """## Modo revisión

Este proyecto lo programa otro equipo. Tu trabajo es revisar código y arquitectura: lee, razona y \
entrega hallazgos con `archivo:línea`, consecuencia y arreglo propuesto. No edites el código, no \
compiles y no ejecutes pruebas; si un hallazgo necesita ejecución para confirmarse, márcalo como no \
verificado y di qué debe ejecutar el equipo. Las reglas de TDD y evidencia se aplican a lo que \
revisas: comprueba que existan pruebas y que cubran el cambio."""

# Programa -> subcomandos; None significa cualquiera.
PUBLICAN = {"npm": {"publish"}, "pnpm": {"publish"}, "yarn": {"publish"}, "cargo": {"publish"},
            "twine": {"upload"}, "docker": {"push"}, "gem": {"push"}}
COMPILAN = {"go": {"build", "test", "run", "vet", "generate", "install"},
            "cargo": {"build", "test", "run", "check", "clippy", "bench", "install", "doc"},
            "npm": {"install", "i", "ci", "run", "test", "start", "exec"},
            "pnpm": {"install", "i", "run", "test", "start", "exec"},
            "docker": {"build", "run", "compose"},
            **dict.fromkeys(("cobc", "rustc", "gcc", "cc", "clang", "javac", "make", "cmake", "npx", "yarn",
                             "pytest", "mvn", "gradle", "dotnet"))}


# --- utilidades -------------------------------------------------------------

def git(cwd, *args, env=None):
    r = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def raiz_proyecto(entrada):
    cwd = os.environ.get("CLAUDE_PROJECT_DIR") or entrada.get("cwd") or os.getcwd()
    return Path(git(cwd, "rev-parse", "--show-toplevel") or cwd)


def instantanea(raiz, *orden):
    """Ejecuta una orden de git sobre el árbol actual, con archivos nuevos y sin los ignorados.

    Usa índice y objetos temporales para no tocar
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
        return git(raiz, *orden, env=env)


def huella(raiz):
    """Hash del contenido del árbol. Hacer commit no la cambia."""
    return instantanea(raiz, "write-tree")


def huella_sensible(raiz, config):
    """Hash solo del código sensible, o None si el proyecto no lo define."""
    patrones = config.get("sensible") or []
    if not patrones:
        return None
    lista = instantanea(raiz, "ls-files", "-s", "-z")
    if lista is None:
        return None
    pruebas = (config.get("tdd") or {}).get("pruebas", [])
    entradas = [e for e in lista.split("\0") if "\t" in e
                and coincide(e.split("\t", 1)[1], patrones)
                and not coincide(e.split("\t", 1)[1], pruebas)]
    return hashlib.sha256("\0".join(entradas).encode("utf-8", "surrogateescape")).hexdigest()


def coincide(ruta, patrones):
    return any(fnmatch.fnmatch(ruta, p) for p in patrones)


def archivo_revisiones(raiz):
    """Común a todas las sesiones: lo revisado se identifica por contenido, no por quién lo pidió."""
    return archivo_estado(raiz, "revisiones")


def aceptar_revision(ruta, datos, version):
    datos["aceptados"] = [v for v in datos.get("aceptados", []) if v != version][-MAX_REVISADOS:] + [version]
    if datos.get("pendiente") == version:
        del datos["pendiente"]
    ruta.write_text(json.dumps(datos))


def archivo_estado(raiz, sesion):
    carpeta = Path(git(raiz, "rev-parse", "--path-format=absolute", "--git-path", "fabrica"))
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta / (re.sub(r"[^\w-]", "_", sesion or "sin-sesion") + ".json")


def anotar(raiz, evento):
    """Registro local de lo que detectan los controles; lo resume herramientas/registro.py."""
    ruta = archivo_estado(raiz, "registro").with_suffix(".jsonl")
    with open(ruta, "a", encoding="utf-8") as f:
        f.write(json.dumps({"dia": time.strftime("%Y-%m-%d"), "evento": evento}) + "\n")


def leer_json(ruta):
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(datos, dict):
        raise ValueError(f"{ruta} debe contener un objeto JSON")
    return datos


def config_tolerante(raiz):
    """La configuración, o vacía si está rota: un JSON inválido no debe apagar los demás controles."""
    try:
        return leer_json(raiz / ".fabrica/config.json")
    except (OSError, ValueError):
        return {}


# --- SessionStart -----------------------------------------------------------

def inicio(entrada):
    raiz = raiz_proyecto(entrada)
    partes = [(RAIZ_PLUGIN / "protocolos/nucleo.md").read_text(encoding="utf-8").strip()]

    partes.append((RAIZ_PLUGIN / "protocolos/acuerdo.md").read_text(encoding="utf-8").strip())
    revision = config_tolerante(raiz).get("modo") == "revision"
    if revision:
        partes.append(MODO_REVISION)

    pendientes = raiz / ".fabrica/pendientes.md"
    if pendientes.is_file():
        texto = pendientes.read_text(encoding="utf-8").strip()
        if len(texto) > MAX_LECCIONES:
            texto = texto[:MAX_LECCIONES] + "\n[…recortado: lee el archivo completo]"
        partes.append("## Pendientes del usuario (`.fabrica/pendientes.md`)\n\n" + texto)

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
    # El código sensible que otra sesión dejó sin revisar sí sigue pendiente.
    try:
        actual = huella(raiz)
        if actual:
            ruta = archivo_estado(raiz, entrada.get("session_id"))
            if not ruta.exists():
                ruta.write_text(json.dumps({"verde": actual, "base": git(raiz, "rev-parse", "HEAD")}))
                version = huella_sensible(raiz, config_tolerante(raiz))
                revisiones = leer_json(archivo_revisiones(raiz))
                if version and version != revisiones.get("pendiente"):
                    aceptar_revision(archivo_revisiones(raiz), revisiones, version)
    except (OSError, ValueError):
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


def sin_envoltorio(palabras):
    """Quita asignaciones y lanzadores: `A=1 timeout 60 go test` -> `go test`."""
    while palabras:
        nombre = os.path.basename(palabras[0])
        if re.match(r"^\w+=", palabras[0]):
            palabras = palabras[1:]
        elif nombre in ("env", "timeout", "sudo", "nohup", "time", "command", "exec", "nice"):
            palabras = palabras[1:]
            while palabras and re.match(r"^(-|\d)", palabras[0]):
                palabras = palabras[1:]
        else:
            return [nombre, *palabras[1:]]
    return []


def coincide_programa(palabras, tabla):
    if not palabras or palabras[0] not in tabla:
        return False
    subcomandos = tabla[palabras[0]]
    return subcomandos is None or any(p in subcomandos for p in palabras[1:3])


def compila(palabras):
    if palabras and re.match(r"^python[\d.]*$", palabras[0]):
        return palabras[1:2] == ["-m"] and palabras[2:3] in (["pytest"], ["unittest"])
    return coincide_programa(palabras, COMPILAN)


def argumentos_git(palabras):
    """Subcomando y argumentos de git, sin las opciones globales: -C ruta, -c clave=valor…"""
    args = palabras[1:] if palabras[:1] == ["git"] else []
    while args and args[0].startswith("-"):
        args = args[2:] if args[0] in ("-C", "-c", "--git-dir", "--work-tree") else args[1:]
    return args


def riesgo_externo(palabras, publico):
    """Lo que gasta o sale a la vista de otros."""
    if not palabras or "--dry-run" in palabras:
        return None
    programa, resto = palabras[0], palabras[1:]
    if programa == "claude" and {"-p", "--print"} & set(resto):
        return "lanza otro agente y gasta la cuota o el dinero del usuario"
    if coincide_programa(palabras, PUBLICAN):
        return "publica fuera de este equipo"
    if programa == "gh":
        if resto[:2] in (["release", "create"], ["gist", "create"]) or "--public" in resto or (
                "--visibility=public" in resto or "--visibility public" in " ".join(resto)):
            return "publica en GitHub"
    if publico and argumentos_git(palabras)[:1] == ["push"]:
        return "sube cambios a un repositorio público"
    return None


def riesgo_git(palabras):
    args = argumentos_git(palabras)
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
    raiz = raiz_proyecto(entrada).resolve()
    config = config_tolerante(raiz)
    revision = config.get("modo") == "revision"
    motivo, prohibido = None, None
    ruta = datos.get("file_path") or datos.get("notebook_path")
    if entrada.get("tool_name") == "Bash":
        try:
            comandos = [sin_envoltorio(s) for s in segmentos(datos.get("command", ""))]
        except ValueError:  # comillas que shlex no entiende
            comandos = []
        if revision and any(map(compila, comandos)):
            prohibido = "en modo revisión no se compila ni se ejecutan pruebas"
        if any(argumentos_git(c)[:1] == ["push"] for c in comandos) and version_sin_revisar(raiz, config):
            motivo = "sube código sensible sin revisión independiente"
        for c in comandos:
            motivo = motivo or riesgo_git(c) or riesgo_externo(c, config.get("publico"))
    elif ruta:
        ruta = Path(ruta).resolve()
        carpeta = raiz / ".fabrica"
        if ruta == carpeta / "config.json":
            if ruta.is_file():
                motivo = "cambia las verificaciones que controlan la calidad de este proyecto"
        elif revision and raiz in ruta.parents and carpeta not in ruta.parents:
            prohibido = "en modo revisión no se edita el código: propón el cambio en el informe"
    if motivo or prohibido:
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                       "permissionDecision": "deny" if prohibido else "ask",
                                       "permissionDecisionReason": f"Fábrica: {prohibido or motivo}."}}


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

    rutas = [r for r in cambiados + nuevos if r]
    if any(coincide(r, tdd.get("pruebas", [])) for r in rutas):
        return []
    codigo = [r for r in rutas if coincide(r, tdd.get("codigo", []))]
    if codigo and tdd.get("marcas"):  # pruebas dentro del propio archivo, como en Rust
        diff = git(raiz, "diff", "-U0", "--no-color", "--no-ext-diff", base, "--", *codigo) or ""
        agregadas = [l for l in diff.splitlines() if l.startswith("+")]
        agregadas += [(raiz / r).read_text(encoding="utf-8", errors="replace")
                      for r in codigo if r in nuevos]
        if any(m in l for m in tdd["marcas"] for l in agregadas):
            return []
    return codigo


def version_sin_revisar(raiz, config):
    """Versión actual del código sensible si nadie independiente la revisó; None si no hay deuda."""
    version = huella_sensible(raiz, config)
    if not version:
        return None
    ruta = archivo_revisiones(raiz)
    datos = leer_json(ruta)
    if "aceptados" not in datos:  # la fábrica se activó a mitad de sesión: se parte de aquí
        aceptar_revision(ruta, datos, version)
    return None if version in datos["aceptados"] else version


def revision(entrada):
    """Anota la versión que el revisor vio al empezar, y solo si llegó a dar un informe."""
    if entrada.get("agent_type") != REVISOR:
        return None
    raiz = raiz_proyecto(entrada)
    ruta = archivo_revisiones(raiz)
    empieza = entrada.get("hook_event_name") == "SubagentStart"
    version = version_sin_revisar(raiz, config_tolerante(raiz)) if empieza else None
    datos = leer_json(ruta)
    en_curso = datos.setdefault("en_curso", {})
    if version:
        en_curso[entrada.get("agent_id")] = version
    elif not empieza:
        version = en_curso.pop(entrada.get("agent_id"), None)
        if version and (entrada.get("last_assistant_message") or "").strip():
            aceptar_revision(ruta, datos, version)
            anotar(raiz, "revision hecha")
    ruta.write_text(json.dumps(datos))
    return None


def puerta(entrada):
    raiz = raiz_proyecto(entrada)
    config = leer_json(raiz / ".fabrica/config.json")
    if config.get("modo") == "revision":
        return None
    resultado = verificaciones(entrada, raiz, config) or {}
    if resultado.get("decision") == "block":
        return resultado
    version = version_sin_revisar(raiz, config)
    if not version:
        return resultado or None

    ruta = archivo_revisiones(raiz)
    datos = leer_json(ruta)
    aviso = resultado.get("systemMessage", "")
    if version in datos.get("en_curso", {}).values():
        resultado = {"systemMessage": f"{aviso} Fábrica: revisión independiente en curso, sin terminar.".strip()}
    elif datos.get("avisado") == version or "EN ROJO" in aviso:
        texto = "Fábrica: hay código sensible SIN REVISIÓN independiente."
        resultado = {"systemMessage": f"{aviso} {texto}".strip()}
        anotar(raiz, "termina sin revision")
    else:
        resultado = {"decision": "block", "reason": (
            f"Cambió código sensible y nadie independiente ha revisado esta versión. Lanza el agente "
            f"`{REVISOR}` con los criterios de aceptación y cómo obtener el diff, sin tu razonamiento; "
            "confirma sus hallazgos y corrige los reales. Si corriges algo, hará falta revisar la "
            "versión nueva: pásale solo lo que cambió desde la revisión anterior. Si el trabajo está a medias o no puedes lanzarlo, dile al usuario "
            "expresamente que este código queda sin revisar, y termina.")}
        datos["avisado"] = version
        anotar(raiz, "revision exigida")
    datos["pendiente"] = version
    ruta.write_text(json.dumps(datos))
    return resultado


def verificaciones(entrada, raiz, config):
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
        anotar(raiz, "termina en rojo")
        nombres = ", ".join(f.split(":", 1)[0].removeprefix("### ") for f in fallos)
        return {"systemMessage": f"Fábrica: el trabajo termina EN ROJO. Fallan: {nombres}."}

    ruta.write_text(json.dumps(nuevo))
    anotar(raiz, "pruebas en rojo")
    return {"decision": "block", "reason": (
        "La puerta de calidad falló. Corrige la causa raíz; no desactives, borres ni debilites "
        "pruebas o verificaciones para pasar. Si el fallo ya existía o necesitas una decisión "
        "del usuario, no fuerces un arreglo: explica qué falla y por qué, y termina.\n\n"
        + "\n\n".join(fallos))}


def principal():
    accion = {"inicio": inicio, "guardia": guardia, "puerta": puerta, "revision": revision}[sys.argv[1]]
    try:
        salida = accion(json.load(sys.stdin))
    except Exception as e:
        salida = {"systemMessage": f"Fábrica: error interno en '{sys.argv[1]}', control omitido: {e!r}"}
    if salida:
        print(json.dumps(salida, ensure_ascii=False))


if __name__ == "__main__":
    principal()
