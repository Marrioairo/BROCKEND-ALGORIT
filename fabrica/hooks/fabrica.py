#!/usr/bin/env python3
"""Hooks de la fábrica. Solo biblioteca estándar.

  inicio   (SessionStart)  inyecta el protocolo y las lecciones del proyecto
  guardia  (PreToolUse)    pide confirmación humana en acciones peligrosas, públicas o con coste
  puerta   (Stop)          ejecuta las verificaciones si el código cambió y exige
                           revisión independiente si cambió código sensible
  revision (SubagentStart, SubagentStop)  anota qué versión revisó el revisor

Un error interno nunca bloquea al agente: se avisa y se deja pasar.
"""
import contextlib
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

try:
    import fcntl
except ImportError:  # Windows: sin bloqueo entre procesos
    fcntl = None

RAIZ_PLUGIN = Path(__file__).resolve().parent.parent
MAX_LECCIONES = 4000  # caracteres: las lecciones se pagan en cada sesión
MAX_TRABAJO = 6000
MAX_SALIDA = 4000
MAX_INTENTOS = 3
TIEMPO_MAX = 300
TIEMPO_TOPE = 840  # por debajo del timeout del hook (900 s)
REVISOR = "fabrica:revisor"
MAX_REVISADOS = 100
MAX_SESIONES = 50
REVISION_MAX = 1800  # segundos: un revisor que no informó en ese tiempo ya no cuenta como en curso
MODO_REVISION = """## Modo revisión

Este proyecto lo programa otro equipo. Tu trabajo es revisar código y arquitectura: lee, razona y \
entrega hallazgos con `archivo:línea`, consecuencia y arreglo propuesto. No edites el código, no \
compiles y no ejecutes pruebas; si un hallazgo necesita ejecución para confirmarse, márcalo como no \
verificado y di qué debe ejecutar el equipo. Las reglas de TDD y evidencia se aplican a lo que \
revisas: comprueba que existan pruebas y que cubran el cambio."""

# Programa -> subcomandos; None significa cualquiera.
PUBLICAN = {**dict.fromkeys(("npm", "pnpm", "yarn", "bun", "cargo", "uv", "poetry", "gradle", "gradlew"), {"publish"}),
            **dict.fromkeys(("docker", "docker-compose", "gem", "dotnet"), {"push"}),
            **dict.fromkeys(("mvn", "mvnw"), {"deploy"}), "twine": {"upload"}}
COMPILAN = {"go": {"build", "test", "run", "vet", "generate", "install"},
            "cargo": {"build", "test", "run", "check", "clippy", "bench", "install", "doc"},
            "npm": {"install", "i", "ci", "run", "test", "t", "start", "exec"},
            "pnpm": {"install", "i", "run", "test", "t", "start", "exec"},
            "bun": {"install", "run", "test", "build"},
            "docker": {"build", "run"}, "docker-compose": {"build", "run", "up"},
            **dict.fromkeys(("cobc", "rustc", "gcc", "g++", "cc", "c++", "clang", "clang++", "javac", "make",
                             "cmake", "npx", "yarn", "pytest", "unittest", "tox", "mvn", "mvnw", "gradle",
                             "gradlew", "dotnet"))}
# Lanzadores -> opciones suyas que llevan un valor aparte.
LANZADORES = {"env": {"-u", "-C"}, "timeout": {"-k", "-s"}, "sudo": {"-u", "-g"}, "nice": {"-n"},
              **dict.fromkeys(("nohup", "time", "command", "exec"), set())}
PALABRAS_SHELL = {"do", "then", "else", "elif", "if", "while", "until", "!", "{"}


# --- utilidades -------------------------------------------------------------

def git(cwd, *args, env=None, entrada=None, limite=None):
    r = subprocess.run(["git", *args], cwd=cwd, env=env, input=entrada, capture_output=True, timeout=limite,
                       encoding="utf-8", errors="surrogateescape")  # los nombres pueden no ser UTF-8
    return r.stdout.strip("\n") if r.returncode == 0 else None


def raiz_proyecto(entrada):
    cwd = os.environ.get("CLAUDE_PROJECT_DIR") or entrada.get("cwd") or os.getcwd()
    return Path(git(cwd, "rev-parse", "--show-toplevel") or cwd)


def instantanea(raiz, *orden, rutas=None, limite=None):
    """Ejecuta una orden de git sobre el árbol actual, con archivos nuevos y sin los ignorados.

    Usa índice y objetos temporales para no tocar el índice del usuario ni dejar basura en su
    repositorio. Con `rutas` solo actualiza esas: el resto queda como esté en el índice.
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
        if rutas is None:
            hecho = git(raiz, "add", "-A", env=env, limite=limite)
        else:
            hecho = not rutas or git(raiz, "add", "-A", "-f", "--pathspec-from-file=-", "--pathspec-file-nul",
                                     env={**env, "GIT_LITERAL_PATHSPECS": "1"}, entrada="\0".join(rutas))
        return None if hecho is None else git(raiz, *orden, env=env)


def huella(raiz, limite=None):
    """Hash del contenido del árbol. Hacer commit no la cambia."""
    return instantanea(raiz, "write-tree", limite=limite)


def definicion_sensible(config):
    """Qué cuenta como código sensible: [patrones, pruebas que no cuentan]."""
    return [config.get("sensible") or [], (config.get("tdd") or {}).get("pruebas") or []]


SIN_ARCHIVOS = hashlib.sha256(b"").hexdigest()  # huella de un proyecto sin código sensible


def huella_sensible(raiz, definicion, ref=None):
    """Hash solo del código sensible, en el árbol de trabajo o en `ref`; None si `ref` no existe."""
    patrones, pruebas = definicion

    def es_sensible(ruta):
        return coincide(ruta, patrones) and not coincide(ruta, pruebas)

    if ref:
        lista = git(raiz, "ls-tree", "-r", "-z", "--full-tree", ref)
        if lista is None:
            return None
    else:
        cambiadas = git(raiz, "ls-files", "-z", "-m", "-d", "-o", "--exclude-standard")
        rutas = {r for r in (cambiadas or "").split("\0") if r and not r.endswith("/") and es_sensible(r)}
        lista = None if cambiadas is None else instantanea(raiz, "ls-files", "-s", "-z", rutas=sorted(rutas))
        if lista is None:
            raise OSError("git no pudo leer el código sensible")
    entradas = []
    for e in lista.split("\0"):
        datos, _, ruta = e.partition("\t")
        if ruta and es_sensible(ruta):
            modo, *_, objeto = [d for d in datos.split() if len(d) > 1]  # sin el número de etapa del índice
            entradas.append(f"{modo} {objeto} {ruta}")
    return hashlib.sha256("\0".join(sorted(entradas)).encode("utf-8", "surrogateescape")).hexdigest()


def coincide(ruta, patrones):
    return any(fnmatch.fnmatch(ruta, p) for p in patrones)


def carpeta_estado(raiz, comun=False):
    """Estado de la fábrica dentro de .git; con `comun`, el que comparten todos los worktrees."""
    if comun:
        carpeta = Path(git(raiz, "rev-parse", "--path-format=absolute", "--git-common-dir")) / "fabrica"
    else:
        carpeta = Path(git(raiz, "rev-parse", "--path-format=absolute", "--git-path", "fabrica"))
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def archivo_estado(raiz, sesion):
    return carpeta_estado(raiz) / (re.sub(r"[^\w-]", "_", sesion or "sin-sesion") + ".json")


def guardar(ruta, datos):
    """Escritura atómica: un corte a medias no deja un JSON ilegible."""
    temporal = ruta.with_name(f"{ruta.name}.{os.getpid()}")
    temporal.write_text(json.dumps(datos), encoding="utf-8")
    os.replace(temporal, ruta)


@contextlib.contextmanager
def revisiones(raiz):
    """Lo revisado y lo pendiente, común a sesiones y worktrees: se identifica por contenido.

    Se lee, se cambia y se guarda bajo bloqueo, porque puede haber varios revisores a la vez.
    """
    carpeta = carpeta_estado(raiz, comun=True)
    ruta = carpeta / "revisiones.json"
    with open(carpeta / "revisiones.lock", "w") as cerrojo:
        if fcntl:
            fcntl.flock(cerrojo, fcntl.LOCK_EX)
        try:
            datos = leer_json(ruta)
        except ValueError:  # ilegible: no se da nada por revisado
            datos = {}
        if ruta.exists() and "definiciones" not in datos:  # ilegible o de una versión anterior
            datos = {"definiciones": [[[], []]]}
        for clave, vacio in (("definiciones", []), ("aceptados", []), ("deuda", []), ("en_curso", {}), ("inicio", {})):
            datos.setdefault(clave, vacio)
        yield datos
        guardar(ruta, datos)


def agregar(lista, version):
    lista[:] = [v for v in lista if v != version][-MAX_REVISADOS:] + [version]


def anotar(raiz, evento):
    """Registro local de lo que detectan los controles; lo resume herramientas/registro.py."""
    with open(carpeta_estado(raiz, comun=True) / "registro.jsonl", "a", encoding="utf-8") as f:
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
    # El código sensible sin revisar que encuentra la sesión no se da por revisado, pero tampoco se le exige.
    try:
        actual = huella(raiz, limite=15)
        if actual:
            ruta = archivo_estado(raiz, entrada.get("session_id"))
            if not ruta.exists():
                guardar(ruta, {"verde": actual, "base": git(raiz, "rev-parse", "HEAD")})
        if git(raiz, "rev-parse", "--git-dir"):
            sesion = entrada.get("session_id") or ""
            with revisiones(raiz) as datos:
                nueva = "hora" not in datos["inicio"].get(sesion, {})
                if nueva:
                    datos["partida"] = git(raiz, "rev-parse", "--verify", "-q", "HEAD")
            version = version_sin_revisar(raiz, config_tolerante(raiz))
            if nueva:
                with revisiones(raiz) as datos:
                    datos["inicio"][sesion] = {"version": version, "hora": int(time.time())}
                    datos["inicio"] = dict(list(datos["inicio"].items())[-MAX_SESIONES:])
    except (OSError, ValueError, subprocess.SubprocessError):
        pass

    return {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                   "additionalContext": "\n\n".join(partes)}}


# --- PreToolUse -------------------------------------------------------------

HEREDOC = re.compile(r"(?<!<)<<-?[ \t]*['\"\\]?([\w.-]+)['\"]?")
# Piezas que hay que mirar enteras: escapes, textos entre comillas, comentarios y saltos de línea.
PIEZAS = re.compile(r"""\\.|'[^']*'|"(?:\\.|[^"\\])*"|(?<![^\s;|&()])\#[^\n]*|\n""", re.S)


def sin_heredocs(comando):
    sin_cierre, desde = set(), 0
    while True:
        m = HEREDOC.search(comando, desde)
        if not m:
            return comando
        desde = m.end()
        linea = comando.find("\n", desde)
        if linea < 0 or m[1] in sin_cierre:
            continue
        cierre = re.compile(rf"^[ \t]*{re.escape(m[1])}[ \t]*$", re.M).search(comando, linea + 1)
        if cierre:
            comando = comando[:m.start()] + comando[m.end():linea] + comando[cierre.end():]
            desde = m.start()
        else:
            sin_cierre.add(m[1])


def limpiar(comando):
    """Quita el texto de los heredocs y los comentarios, y deja una orden por línea separada con `;`."""
    return PIEZAS.sub(lambda m: {"\\\n": " ", "\n": " ; "}.get(m[0], "" if m[0][0] == "#" else m[0]),
                      sin_heredocs(comando))


def segmentos(comando):
    """Divide una línea de shell en comandos simples, respetando comillas. Una redirección no lo parte."""
    comando = limpiar(comando)
    lector = shlex.shlex(comando, posix=True, punctuation_chars=True)
    lector.whitespace_split = True
    lector.commenters = ""
    try:
        palabras = list(lector)
    except ValueError:  # comillas que shlex no entiende: mejor una división tosca que ninguna
        palabras = re.sub(r"([;&|]+)", r" \1 ", re.sub(r"['\"]", "", comando)).split()
    actual = []
    for t in palabras + [";"]:
        if set(t) <= set("<>&") and set(t) & set("<>"):
            continue
        if t and set(t) <= set("();<>|&"):
            if actual:
                yield actual
            actual = []
        else:
            actual.append(t)


def ordenes(comando):
    """Los comandos que ejecuta una línea, sin envoltorios y entrando en `bash -c '…'`."""
    for s in segmentos(comando):
        palabras = sin_envoltorio(s)
        interno = next((i for i, p in enumerate(palabras[:4]) if re.match(r"^-\w*c$", p)), None)
        if palabras and palabras[0] in ("bash", "sh", "zsh") and interno and len(palabras) > interno + 1:
            yield from ordenes(palabras[interno + 1])
        elif palabras:
            yield palabras


def sin_envoltorio(palabras):
    """Quita asignaciones y lanzadores: `A=1 timeout 60 go test` -> `go test`."""
    while palabras:
        nombre = os.path.basename(palabras[0])
        if re.match(r"^\w+=", palabras[0]) or nombre in PALABRAS_SHELL:
            palabras = palabras[1:]
        elif nombre in LANZADORES:
            palabras = palabras[1:]
            while palabras and re.match(r"^(-|\d)", palabras[0]):
                palabras = palabras[2 if palabras[0] in LANZADORES[nombre] else 1:]
        elif nombre in ("uv", "poetry", "pipenv") and palabras[1:2] == ["run"] or (
                re.match(r"^python[\d.]*$", nombre) and palabras[1:2] == ["-m"]):
            palabras = palabras[2:]
        elif nombre == "docker" and palabras[1:2] == ["compose"]:
            return ["docker-compose", *palabras[2:]]
        else:
            return [nombre, *palabras[1:]]
    return []


def coincide_programa(palabras, tabla, profundidad):
    """Si es un programa de la tabla con uno de sus subcomandos entre sus primeras palabras."""
    if not palabras or palabras[0] not in tabla:
        return False
    subcomandos = tabla[palabras[0]]
    sueltas = [p for p in palabras[1:] if not p.startswith("-")]
    return subcomandos is None or any(p in subcomandos for p in sueltas[:profundidad])


def modifica_codigo(palabras):
    """Formas habituales de editar desde la terminal; no pretende cubrirlas todas."""
    programa, resto = palabras[0], palabras[1:]
    if programa in ("sed", "perl"):
        letras = r"^-[a-zA-Z]*i" if programa == "sed" else r"^-[pn0lwe]*i"
        return any(re.match(letras, p) or p.startswith("--in-place") for p in resto)
    if programa in ("cargo", "go") and resto[:1] == ["fmt"]:
        return "--check" not in resto
    return programa == "gofmt" and "-w" in resto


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
    if coincide_programa(palabras, PUBLICAN, 3) or (programa == "docker" and "--push" in resto):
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


def riesgo_revision(raiz, config):
    try:
        version = version_sin_revisar(raiz, config)
        if version:
            with revisiones(raiz) as datos:
                agregar(datos["deuda"], version)
    except (OSError, ValueError, subprocess.SubprocessError):
        return "no se pudo comprobar si hay código sensible sin revisión independiente"
    return "sube código sensible sin revisión independiente" if version else None


def relativas(raiz, *rutas):
    """Cómo se llama cada ruta desde el proyecto, aunque se haya llegado a él por un enlace.

    Solo se resuelve hasta la raíz: por debajo el protegido puede ser un enlace.
    """
    for ruta in rutas:
        for base in ruta.parents:
            if base.resolve() == raiz:
                yield ruta.relative_to(base).as_posix()


def guardia(entrada):
    datos = entrada.get("tool_input") or {}
    raiz = raiz_proyecto(entrada).resolve()
    config = config_tolerante(raiz)
    revision = config.get("modo") == "revision"
    motivo, prohibido = None, None
    ruta = datos.get("file_path") or datos.get("notebook_path")
    if entrada.get("tool_name") == "Bash":
        comandos = list(ordenes(datos.get("command", "")))
        if revision and any(coincide_programa(c, COMPILAN, 2) for c in comandos):
            prohibido = "en modo revisión no se compila ni se ejecutan pruebas"
        elif revision and any(map(modifica_codigo, comandos)):
            prohibido = "en modo revisión no se edita el código: propón el cambio en el informe"
        motivos = [riesgo_git(c) or riesgo_externo(c, config.get("publico")) for c in comandos]
        if any(argumentos_git(c)[:1] == ["push"] for c in comandos):
            motivos.append(riesgo_revision(raiz, config))
        motivo = "; ".join(dict.fromkeys(filter(None, motivos)))
    elif ruta:
        escrita = Path(os.path.abspath(ruta))  # sin seguir enlaces: el protegido puede ser uno
        ruta = Path(ruta).resolve()
        carpeta = raiz / ".fabrica"
        if ruta == carpeta / "config.json":
            if ruta.is_file():
                motivo = "cambia las verificaciones que controlan la calidad de este proyecto"
        elif revision and raiz in ruta.parents and carpeta not in ruta.parents:
            prohibido = "en modo revisión no se edita el código: propón el cambio en el informe"
        elif ruta.is_file() and any(coincide(r, config.get("protegido") or [])
                                    for r in relativas(raiz, ruta, escrita,
                                                       escrita.parent.resolve() / escrita.name)):
            motivo = "cambia un escenario, una regla o un control protegido; lo aprueba una persona"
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


def integrada(raiz, definicion):
    """Huella del punto donde esta rama se separó de la principal remota: lo de antes no es trabajo de aquí."""
    for rama in ("origin/HEAD", "origin/main", "origin/master"):
        base = git(raiz, "merge-base", "HEAD", f"refs/remotes/{rama}")
        if base:
            return huella_sensible(raiz, definicion, base)
    return None


def version_sin_revisar(raiz, config):
    """Versión actual del código sensible si nadie independiente la revisó; None si no hay deuda.

    Cuenta como revisado lo que vio el revisor, lo que ya estaba en la rama principal remota y el
    commit con el que empezó la sesión que activó el control. Lo que fue deuda solo lo salda el revisor.
    """
    definicion = definicion_sensible(config)
    if not definicion[0] or not git(raiz, "rev-parse", "--git-dir"):
        return None
    version = huella_sensible(raiz, definicion)
    comun = integrada(raiz, definicion)
    with revisiones(raiz) as datos:
        aceptados, deuda, definiciones = datos["aceptados"], datos["deuda"], datos["definiciones"]
        if definicion not in definiciones:  # control recién activado, o cambió qué es sensible
            commit = datos.get("partida")
            partida = huella_sensible(raiz, definicion, commit) if commit else SIN_ARCHIVOS
            limpia = not definiciones or not commit or bool(definiciones[-1][0]) and (
                huella_sensible(raiz, definiciones[-1], commit) in [*aceptados, integrada(raiz, definiciones[-1])])
            if partida not in deuda and limpia and "partida" in datos:
                agregar(aceptados, partida)
            elif version == SIN_ARCHIVOS:
                agregar(aceptados, version)
            definiciones[:] = definiciones[-MAX_SESIONES:] + [definicion]
        return None if version in aceptados or (version == comun and version not in deuda) else version


def revision(entrada):
    """Anota la versión que el revisor vio al empezar, y solo si llegó a dar un informe."""
    raiz = raiz_proyecto(entrada)
    if entrada.get("agent_type") != REVISOR or not git(raiz, "rev-parse", "--git-dir"):
        return None
    agente = str(entrada.get("agent_id"))
    if entrada.get("hook_event_name") == "SubagentStart":
        version = version_sin_revisar(raiz, config_tolerante(raiz))
        if version:
            with revisiones(raiz) as datos:
                datos["en_curso"][agente] = {"version": version, "sesion": entrada.get("session_id"),
                                             "hora": time.time()}
        return None
    with revisiones(raiz) as datos:
        vista = datos["en_curso"].pop(agente, None)
        hecha = vista and (entrada.get("last_assistant_message") or "").strip()
        if hecha:
            agregar(datos["aceptados"], vista["version"])
    if hecha:
        anotar(raiz, "revision hecha")
    return None


def puerta(entrada):
    raiz = raiz_proyecto(entrada)
    config = leer_json(raiz / ".fabrica/config.json")
    if config.get("modo") == "revision":
        return None
    # Cada control por su lado: que uno falle no apaga el otro.
    resultado = None
    for control in (verificaciones, exigir_revision):
        try:
            resultado = control(entrada, raiz, config, resultado)
        except Exception as e:
            resultado = con_aviso(resultado, f"Fábrica: error interno en {control.__name__}, control omitido: {e!r}")
    return resultado


def con_aviso(resultado, texto):
    resultado = resultado or {}
    return {**resultado, "systemMessage": f"{resultado.get('systemMessage', '')} {texto}".strip()}


def confirmada_antes(raiz, config, version, hora, deuda):
    """Si la versión ya estaba en un commit anterior a la sesión, o vino de la rama remota que se sigue.

    Es lo normal al abrir la rama de otra persona o traer lo que subió. Si no consta cuándo empezó la
    sesión, no se sabe quién hizo el último commit: también se avisa sin obligar.
    """
    if hora is None:
        commits = ["HEAD"]
    else:
        commits = [git(raiz, "rev-list", "-1", f"--before={hora - 1}", "HEAD"),
                   None if version in deuda else git(raiz, "rev-parse", "-q", "--verify", "@{upstream}")]
    definicion = definicion_sensible(config)
    return any(c and version == huella_sensible(raiz, definicion, c) for c in commits)


def exigir_revision(entrada, raiz, config, resultado):
    if (resultado or {}).get("decision") == "block":
        return resultado
    version = version_sin_revisar(raiz, config)
    if not version:
        return resultado
    with revisiones(raiz) as datos:
        sesion = entrada.get("session_id")
        al_empezar = datos["inicio"].setdefault(sesion or "", {})
        en_curso = any(r["version"] == version and r["sesion"] == sesion and time.time() - r["hora"] < REVISION_MAX
                       for r in datos["en_curso"].values())
        en_rojo = "EN ROJO" in (resultado or {}).get("systemMessage", "")
        evento = None
        if al_empezar.get("version") == version or confirmada_antes(
                raiz, config, version, al_empezar.get("hora"), datos["deuda"]):
            if al_empezar.get("avisada") != version:
                al_empezar["avisada"] = version
                resultado = con_aviso(resultado, "Fábrica: hay código sensible SIN REVISIÓN independiente, "
                                                 "anterior a esta sesión.")
        else:
            agregar(datos["deuda"], version)
            if en_curso:
                resultado = con_aviso(resultado, "Fábrica: código sensible SIN REVISIÓN todavía; el revisor "
                                                 "sigue en curso.")
            elif datos.get("avisado") == version or en_rojo:
                resultado = con_aviso(resultado, "Fábrica: hay código sensible SIN REVISIÓN independiente.")
                evento = "termina sin revision" if datos.get("sin_revision") != version else None
                datos["sin_revision"] = version
            else:
                datos["avisado"] = version
                evento = "revision exigida"
                resultado = {**(resultado or {}), "decision": "block", "reason": (
                    f"Cambió código sensible y nadie independiente ha revisado esta versión. Lanza el agente "
                    f"`{REVISOR}` con los criterios de aceptación y cómo obtener el diff, sin tu razonamiento; "
                    "confirma sus hallazgos y corrige los reales. Si corriges algo, hará falta revisar la "
                    "versión nueva: pásale solo lo que cambió desde la revisión anterior. Si el trabajo está "
                    "a medias o no puedes lanzarlo, dile al usuario expresamente que este código queda sin "
                    "revisar, y termina.")}
    if evento:
        anotar(raiz, evento)
    return resultado


def verificaciones(entrada, raiz, config, _):
    verificar = config.get("verificar") or {}
    if not verificar:
        return None
    antes = huella(raiz)
    if not antes:
        return None

    ruta = archivo_estado(raiz, entrada.get("session_id"))
    try:
        estado = leer_json(ruta)
    except ValueError:
        estado = {}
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
        guardar(ruta, nuevo)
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
        guardar(ruta, nuevo)
        anotar(raiz, "termina en rojo")
        nombres = ", ".join(f.split(":", 1)[0].removeprefix("### ") for f in fallos)
        return {"systemMessage": f"Fábrica: el trabajo termina EN ROJO. Fallan: {nombres}."}

    guardar(ruta, nuevo)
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
        print(json.dumps(salida))


if __name__ == "__main__":
    principal()
