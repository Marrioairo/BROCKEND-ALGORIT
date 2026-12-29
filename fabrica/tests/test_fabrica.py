import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "hooks/fabrica.py"


class Skills(unittest.TestCase):
    def test_toda_referencia_a_una_pieza_existe(self):
        plugin = SCRIPT.parent.parent
        existentes = {p.parent.name for p in plugin.glob("skills/*/SKILL.md")}
        existentes |= {p.stem for p in plugin.glob("agents/*.md")}
        for archivo in [*plugin.rglob("*.md"), plugin.parent / "README.md"]:
            for nombre in re.findall(r"fabrica:([a-z-]+)", archivo.read_text(encoding="utf-8")):
                self.assertIn(nombre, existentes, archivo)


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name).resolve()
        self.git("init", "-q")
        self.escribir("a.txt", "1")
        self.commit()

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c",
                               "commit.gpgsign=false", *args], cwd=self.repo, check=True,
                              capture_output=True, text=True).stdout

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def escribir(self, ruta, texto):
        destino = self.repo / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")

    def hook(self, accion, **entrada):
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.repo)}
        r = subprocess.run([sys.executable, str(SCRIPT), accion], env=env, text=True,
                           input=json.dumps({"session_id": "s", **entrada}), capture_output=True)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return json.loads(r.stdout) if r.stdout else None


class Inicio(Base):
    def contexto(self):
        return self.hook("inicio")["hookSpecificOutput"]["additionalContext"]

    def test_inyecta_protocolo_y_sugiere_iniciar(self):
        c = self.contexto()
        self.assertIn("Protocolo de la fábrica", c)
        self.assertIn("/fabrica:iniciar", c)

    def test_inyecta_el_acuerdo_de_trabajo(self):
        self.assertIn("Acuerdo de trabajo", self.contexto())

    def test_avisa_del_modo_revision(self):
        self.escribir(".fabrica/config.json", "{}")
        self.assertNotIn("Modo revisión", self.contexto())
        self.escribir(".fabrica/config.json", '{"modo": "revision"}')
        self.assertIn("Modo revisión", self.contexto())

    def test_inyecta_los_pendientes(self):
        self.escribir(".fabrica/pendientes.md", "- [ ] LLAMAR")
        self.assertIn("LLAMAR", self.contexto())

    def test_config_rota_no_impide_inyectar_el_protocolo(self):
        self.escribir(".fabrica/config.json", "{roto")
        self.assertIn("Protocolo de la fábrica", self.contexto())

    def test_inyecta_lecciones_recortadas(self):
        self.escribir(".fabrica/config.json", "{}")
        self.escribir(".fabrica/lecciones.md", "VIEJA" + "x" * 5000 + "NUEVA")
        c = self.contexto()
        self.assertIn("NUEVA", c)
        self.assertNotIn("VIEJA", c)
        self.assertNotIn("/fabrica:iniciar", c)

    def test_reinyecta_el_trabajo_de_la_rama_actual(self):
        self.git("checkout", "-qb", "claude/x")
        self.escribir(".fabrica/trabajo/claude-x.md", "ESTE" + "x" * 7000 + "FINAL")
        self.escribir(".fabrica/trabajo/otra.md", "AJENO")
        c = self.contexto()
        self.assertIn("ESTE", c)
        self.assertIn("recortado", c)
        self.assertNotIn("FINAL", c)
        self.assertNotIn("AJENO", c)


class Guardia(Base):
    def decide(self, comando):
        r = self.hook("guardia", tool_name="Bash", tool_input={"command": comando})
        return r and r["hookSpecificOutput"]["permissionDecision"]

    def test_pide_confirmacion(self):
        for c in ("git push --force", "git push -uf origin x", "git push origin +main",
                  "cd x && git reset --hard HEAD~1", "git -C /x clean -fd", "git commit -n -m x",
                  "A=1 git commit --no-verify -m x", "echo hola\ngit checkout -- .", "git restore ."):
            self.assertEqual(self.decide(c), "ask", c)

    def test_deja_pasar(self):
        for c in ("git push -u origin rama", "git push --force-with-lease", "git status",
                  "git commit -m 'explica git push --force'", "git clean -nfd", "git checkout -b x",
                  "git restore --staged .", "echo 'sin cerrar", "git", ""):
            self.assertIsNone(self.decide(c), c)

    def test_pregunta_antes_de_publicar_o_gastar(self):
        for c in ("npm publish", "cargo publish --dry-run=false", "twine upload dist/*", "gh release create v1",
                  "gh repo create x --public", "gh repo edit --visibility public", "gh gist create a.txt",
                  "docker push x/y", "claude -p 'haz algo'", "timeout 60 claude --print hola",
                  "cd x && env A=1 claude --model opus -p hola"):
            self.assertEqual(self.decide(c), "ask", c)
        for c in ("npm run build", "gh repo create x --private", "gh release list", "claude plugin validate .",
                  "docker build .", "echo 'npm publish'", "timeout", "env"):
            self.assertIsNone(self.decide(c), c)

    def test_en_un_repositorio_publico_subir_es_publicar(self):
        self.assertIsNone(self.decide("git push origin rama"))
        self.escribir(".fabrica/config.json", '{"publico": true}')
        self.assertEqual(self.decide("git push origin rama"), "ask")
        self.assertEqual(self.decide("git -C /x push"), "ask")
        for c in ("git push --dry-run", "git status", "git log --grep push", "git stash push"):
            self.assertIsNone(self.decide(c), c)

    def test_en_modo_revision_no_se_edita_ni_se_compila(self):
        self.escribir(".fabrica/config.json", '{"modo": "revision"}')
        for c in ("go test ./...", "cargo build", "cobc -x a.cbl", "npm install", "make", "python3 -m pytest",
                  "cd x && timeout 9 go run ."):
            self.assertEqual(self.decide(c), "deny", c)
        for c in ("git diff main", "grep -rn x .", "cat Makefile", "go version"):
            self.assertIsNone(self.decide(c), c)
        self.assertEqual(self.decide("git push --force"), "ask")

        def editar(herramienta, clave, ruta):
            r = self.hook("guardia", tool_name=herramienta, tool_input={clave: str(ruta)})
            return r and r["hookSpecificOutput"]["permissionDecision"]
        self.assertEqual(editar("Edit", "file_path", self.repo / "a.txt"), "deny")
        self.assertEqual(editar("Write", "file_path", self.repo / "nuevo.go"), "deny")
        self.assertEqual(editar("NotebookEdit", "notebook_path", self.repo / "a.ipynb"), "deny")
        self.assertIsNone(editar("Write", "file_path", self.repo / ".fabrica/trabajo/revision.md"))
        self.assertIsNone(editar("Write", "file_path", self.repo.parent / "informe.md"))
        self.assertEqual(editar("Write", "file_path", self.repo / ".fabrica/config.json"), "ask")

    def test_entiende_ordenes_de_varias_lineas(self):
        for c in ("# Subir la rama\ngit push --force", "git add . # todo\ngit push --force",
                  "curl http://x/y#z && git push --force", "# don't\ngit push --force",
                  "git commit -F - <<'EOF'\nDon't # nada\nEOF\ngit push --force",
                  "git commit -m \"$(cat <<'EOF'\nDon't \"x\"\nEOF\n)\" && git push --force",
                  "for f in a b; do claude -p x; done", "if npm test; then npm publish; fi",
                  "if true; then\n  git push --force\nfi", "! git push --force", "{ git push --force; }",
                  "bash -c 'cd x && git push --force'", "git push \\\n  --force", "git push > log --force",
                  "sudo -u ana git push --force", "echo it's; git push --force"):
            self.assertEqual(self.decide(c), "ask", c)
        for c in ("cat > a.md <<'EOF'\nnpm publish\ngit push --force\nEOF", "# git push --force",
                  "ls # git push --force", "ls # antes; git push --force", "git commit -m 'uno\n# dos\ngit push --force'", "echo $((1<<2))",
                  "grep x <<< 'git push --force'", "echo a > npm publish"):
            self.assertIsNone(self.decide(c), c)

    def test_no_se_atasca_con_ordenes_largas(self):
        for c in ("python3 -c '" + "cout << x;\n" * 20000 + "'", "cat > a.cpp <<'FIN.CPP'\n" + "cout << x;\n" * 20000 + "FIN.CPP",
                  "cat <<EOF\n" + "texto it's largo\n" * 15000):
            antes = time.monotonic()
            self.decide(c + "\n")
            self.assertLess(time.monotonic() - antes, 2, c[:20])
        self.assertEqual(self.decide("cat <<A <<'B'\nit's\nA\nit's\nB\ngit push --force"), "ask")

    def test_reconoce_otras_formas_de_publicar(self):
        for c in ("python3 -m twine upload dist/*", "docker buildx build --push .", "docker build --push .",
                  "pnpm --filter foo publish", "uv publish", "poetry publish", "mvn -B clean deploy",
                  "dotnet nuget push a.nupkg", "docker compose -f a.yml push", "uv run twine upload dist/*"):
            self.assertEqual(self.decide(c), "ask", c)
        for c in ("docker buildx build .", "mvn package", "docker compose ps", "uv run app.py", "python3 -m venv x"):
            self.assertIsNone(self.decide(c), c)

    def test_modo_revision_reconoce_ordenes_habituales(self):
        self.escribir(".fabrica/config.json", '{"modo": "revision"}')
        for c in ("# pruebas\npytest", "./gradlew test", "./mvnw test", "uv run pytest", "poetry run pytest -q",
                  "g++ a.cpp", "tox", "bun test", "npm t", "docker compose up", "python3.12 -m unittest",
                  "sed -i s/a/b/ src/auth.py", "sed -n -i.bak p x", "perl -pi -e x a", "cargo fmt", "gofmt -w ."):
            self.assertEqual(self.decide(c), "deny", c)
        for c in ("docker compose ps", "sed -n 1,9p a.py", "cargo fmt --check", "gofmt -l .", "npm view x",
                  "git log --grep=test", "perl -ne print a"):
            self.assertIsNone(self.decide(c), c)

    def test_cambiar_lo_protegido_pide_permiso(self):
        self.escribir(".fabrica/config.json", '{"protegido": ["features/*", "reglas.json"]}')
        self.escribir("features/a.feature", "x")
        self.escribir("reglas.json", "{}")

        def editar(ruta):
            r = self.hook("guardia", tool_name="Edit", tool_input={"file_path": str(self.repo / ruta)})
            return r and r["hookSpecificOutput"]["permissionDecision"]
        self.assertEqual(editar("features/a.feature"), "ask")
        self.assertEqual(editar("features/../reglas.json"), "ask")
        self.assertIsNone(editar("features/nuevo.feature"))
        self.assertIsNone(editar("a.txt"))
        self.assertIsNone(editar("../features/a.feature"))
        self.escribir("comun/r.json", "{}")
        (self.repo / "reglas.json").unlink()
        (self.repo / "reglas.json").symlink_to("comun/r.json")
        self.assertEqual(editar("reglas.json"), "ask")
        (self.repo / "alias").symlink_to("features/a.feature")
        self.assertEqual(editar("alias"), "ask")
        atajo = Path(tempfile.mkdtemp()) / "atajo"
        self.addCleanup(shutil.rmtree, atajo.parent)
        atajo.symlink_to(self.repo)
        self.assertEqual(editar(atajo / "reglas.json"), "ask")
        shutil.rmtree(self.repo / "features")
        self.escribir("comun/a.feature", "x")
        (self.repo / "features").symlink_to("comun")
        self.assertEqual(editar(atajo / "features/a.feature"), "ask")
        (self.repo / "comun/b").write_text("x")
        (self.repo / "comun/a.feature").unlink()
        (self.repo / "features").unlink()
        (self.repo / "features").mkdir()
        (self.repo / "features/a.feature").symlink_to("../comun/b")
        (self.repo / "otra").symlink_to("features")
        self.assertEqual(editar("otra/a.feature"), "ask")
        self.escribir(".fabrica/config.json", '{"modo": "revision", "protegido": ["features/*"]}')
        self.assertEqual(editar("features/a.feature"), "deny")

    def test_protege_config_existente(self):
        def editar(ruta):
            return self.hook("guardia", tool_name="Write", tool_input={"file_path": str(self.repo / ruta)})
        self.assertIsNone(editar(".fabrica/config.json"))
        self.escribir(".fabrica/config.json", "{}")
        self.assertIsNotNone(editar(".fabrica/config.json"))
        self.assertIsNone(editar("a.txt"))


class Puerta(Base):
    def configurar(self, comando, **extra):
        self.escribir(".fabrica/config.json", json.dumps({"verificar": {"p": comando}, **extra}))
        self.commit()
        self.hook("inicio")

    def bloquea(self, **entrada):
        return (self.hook("puerta", **entrada) or {}).get("decision") == "block"

    def test_sin_config_o_sin_cambios_no_hace_nada(self):
        self.escribir("a.txt", "2")
        self.assertIsNone(self.hook("puerta"))
        self.configurar("false")
        self.assertIsNone(self.hook("puerta"))

    def test_en_modo_revision_no_ejecuta_nada(self):
        self.configurar("touch .git/corrio; false", modo="revision")
        self.escribir("a.txt", "2")
        self.assertIsNone(self.hook("puerta"))
        self.assertFalse((self.repo / ".git/corrio").exists())

    def test_cambios_previos_a_la_sesion_no_cuentan(self):
        self.configurar("false")
        self.escribir("a.txt", "previo")
        self.hook("inicio", session_id="otra")
        self.assertIsNone(self.hook("puerta", session_id="otra"))

    def test_bloquea_y_luego_pasa_al_corregir(self):
        self.configurar("grep -q bien a.txt || { echo DETALLE; false; }")
        self.escribir("a.txt", "mal")
        self.assertIn("DETALLE", self.hook("puerta")["reason"])
        self.escribir("a.txt", "bien")
        self.assertIn("verde", self.hook("puerta", stop_hook_active=True)["systemMessage"])
        self.assertIsNone(self.hook("puerta"))

    def test_detecta_archivos_nuevos_y_cambios_ya_commiteados(self):
        self.configurar("false")
        self.escribir("nuevo.txt", "x")
        self.assertTrue(self.bloquea())
        self.commit()
        self.assertTrue(self.bloquea())

    def test_sin_avance_libera_en_rojo_y_no_insiste(self):
        self.configurar("echo x >> .git/veces; false")
        self.escribir("a.txt", "mal")
        self.assertTrue(self.bloquea())
        self.assertIn("EN ROJO", self.hook("puerta", stop_hook_active=True)["systemMessage"])
        self.assertIn("siguen en rojo", self.hook("puerta")["systemMessage"])
        self.assertEqual((self.repo / ".git/veces").read_text(), "x\nx\n")

    def test_respeta_max_intentos(self):
        self.configurar("false", max_intentos=2)
        resultados = []
        for i in range(3):
            self.escribir("a.txt", f"mal {i}")
            resultados.append(self.bloquea(stop_hook_active=i > 0))
        self.assertEqual(resultados, [True, True, False])

    TDD = {"codigo": ["src/*"], "pruebas": ["tests/*"]}

    def test_tdd_recuerda_una_vez_si_faltan_pruebas(self):
        self.configurar("true", tdd=self.TDD)
        self.escribir("src/sub/ñ.py", "1")
        self.commit()
        self.assertIn("src/sub/ñ.py", self.hook("puerta")["reason"])
        self.assertIsNone(self.hook("puerta", stop_hook_active=True))
        self.escribir("src/b.py", "2")
        self.assertFalse(self.bloquea())

    def test_tdd_calla_si_hay_pruebas_o_no_hay_codigo(self):
        self.configurar("true", tdd=self.TDD)
        self.escribir("a.txt", "doc")
        self.assertFalse(self.bloquea())
        self.escribir("src/a.py", "1")
        self.escribir("tests/t.py", "1")
        self.assertFalse(self.bloquea())

    def test_tdd_reconoce_pruebas_dentro_del_archivo(self):
        self.escribir("src/viejo.rs", "fn a() {}\n#[test]\nfn t() {}\n")
        self.configurar("true", tdd={**self.TDD, "marcas": ["#[test]"]})
        self.escribir("src/viejo.rs", "fn b() {}\n#[test]\nfn t() {}\n")
        self.assertTrue(self.bloquea())
        self.hook("inicio", session_id="z")
        self.escribir("src/nuevo.rs", "#[test]\nfn n() {}\n")
        self.assertFalse(self.bloquea(session_id="z"))

    def test_corta_por_tiempo(self):
        self.configurar("sleep 30 & sleep 30", tiempo_max=1)
        self.escribir("a.txt", "x")
        self.assertIn("cortado", self.hook("puerta")["reason"])

    def test_no_toca_el_indice_del_usuario(self):
        self.configurar("true")
        self.escribir("nuevo.txt", "x")
        antes = self.git("status", "--porcelain"), self.git("count-objects")
        self.hook("puerta")
        self.assertEqual(antes, (self.git("status", "--porcelain"), self.git("count-objects")))

    def test_config_rota_avisa_sin_bloquear(self):
        self.escribir(".fabrica/config.json", "{roto")
        self.assertIn("error interno", self.hook("puerta")["systemMessage"])


class Revision(Base):
    """El código sensible exige una revisión independiente de su versión exacta."""

    def setUp(self):
        super().setUp()
        self.escribir(".fabrica/config.json", json.dumps(
            {"sensible": ["*auth*.py"], "tdd": {"codigo": ["*.py"], "pruebas": ["tests/*"]}}))
        self.escribir("auth.py", "1")
        self.commit()
        self.hook("inicio")

    def revisar(self, tipo="fabrica:revisor", durante=None, mensaje="Sin hallazgos"):
        self.hook("revision", hook_event_name="SubagentStart", agent_id="r", agent_type=tipo)
        if durante:
            self.escribir(*durante)
        self.hook("revision", hook_event_name="SubagentStop", agent_id="r", agent_type=tipo,
                  last_assistant_message=mensaje)

    def bloquea(self, **entrada):
        return (self.hook("puerta", **entrada) or {}).get("decision") == "block"

    def push(self):
        r = self.hook("guardia", tool_name="Bash", tool_input={"command": "git push origin x"})
        return r and r["hookSpecificOutput"]["permissionDecisionReason"]

    def test_sin_cambios_sensibles_no_pide_nada(self):
        self.escribir("a.txt", "2")
        self.escribir("tests/test_auth.py", "2")
        self.assertIsNone(self.hook("puerta"))
        self.assertIsNone(self.push())

    def test_exige_revision_y_la_acepta(self):
        self.escribir("auth.py", "2")
        r = self.hook("puerta")
        self.assertEqual(r["decision"], "block")
        self.assertIn("fabrica:revisor", r["reason"])
        self.assertIn("sin revisión", self.push())
        self.revisar()
        self.escribir("a.txt", "otro archivo no invalida la revisión")
        self.commit()
        self.assertIsNone(self.hook("puerta"))
        self.assertIsNone(self.push())

    def test_saltarsela_se_ve_siempre(self):
        self.escribir("auth.py", "2")
        self.assertTrue(self.bloquea())
        for _ in range(2):
            self.assertIn("SIN REVISIÓN", self.hook("puerta", stop_hook_active=True)["systemMessage"])

    def test_cambiar_despues_de_revisar_exige_otra(self):
        self.escribir("auth.py", "2")
        self.revisar()
        self.escribir("auth.py", "3")
        self.assertTrue(self.bloquea())

    def test_cambiar_durante_la_revision_exige_otra(self):
        self.escribir("auth.py", "2")
        self.revisar(durante=("auth.py", "3"))
        self.assertTrue(self.bloquea())

    def test_solo_cuenta_el_revisor_y_si_termino(self):
        self.escribir("auth.py", "2")
        self.revisar(tipo="general-purpose")
        self.assertIsNotNone(self.push())
        self.revisar(mensaje="")
        self.assertIsNotNone(self.push())

    def test_espera_a_una_revision_en_segundo_plano(self):
        self.escribir("auth.py", "2")
        self.hook("revision", hook_event_name="SubagentStart", agent_id="r", agent_type="fabrica:revisor")
        self.assertIn("en curso", self.hook("puerta")["systemMessage"])
        self.assertIsNotNone(self.push())
        self.hook("inicio", session_id="otra")
        self.hook("revision", hook_event_name="SubagentStop", agent_id="r", agent_type="fabrica:revisor",
                  last_assistant_message="")
        self.assertTrue(self.bloquea())

    def test_un_revisor_que_no_termina_no_cuenta_para_siempre(self):
        self.escribir("auth.py", "2")
        self.hook("revision", hook_event_name="SubagentStart", agent_id="r", agent_type="fabrica:revisor")
        self.assertIn("SIN REVISIÓN", self.hook("puerta")["systemMessage"])
        self.assertTrue(self.bloquea(session_id="otra"))
        ruta = self.repo / ".git/fabrica/revisiones.json"
        datos = json.loads(ruta.read_text())
        datos["en_curso"]["r"]["hora"] -= 24 * 3600
        datos["avisado"] = None
        ruta.write_text(json.dumps(datos))
        self.assertTrue(self.bloquea())

    def test_revisores_en_paralelo_no_se_pisan(self):
        self.escribir("auth.py", "2")
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.repo)}

        def lanzar(evento):
            procesos = [subprocess.Popen([sys.executable, str(SCRIPT), "revision"], env=env, text=True,
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE) for _ in range(6)]
            for i, p in enumerate(procesos):
                p.stdin.write(json.dumps({"session_id": "s", "agent_id": str(i), "agent_type": "fabrica:revisor",
                                          "hook_event_name": evento, "last_assistant_message": "ok"}))
                p.stdin.close()
            for p in procesos:
                p.wait()
                self.assertEqual(p.stdout.read(), "")
                p.stdout.close()
        ruta = self.repo / ".git/fabrica/revisiones.json"
        for _ in range(3):
            lanzar("SubagentStart")
            self.assertEqual(len(json.loads(ruta.read_text())["en_curso"]), 6)
            lanzar("SubagentStop")
            self.assertEqual(json.loads(ruta.read_text())["en_curso"], {})
            self.assertIsNone(self.push())
            self.escribir("auth.py", (self.repo / "auth.py").read_text() + "x")

    def test_sin_git_el_revisor_no_da_error(self):
        with tempfile.TemporaryDirectory() as d:
            self.repo = Path(d)
            self.escribir(".fabrica/config.json", '{"sensible": ["*.py"]}')
            for evento in ("SubagentStart", "SubagentStop"):
                self.assertIsNone(self.hook("revision", hook_event_name=evento, agent_id="r",
                                            agent_type="fabrica:revisor", last_assistant_message="ok"))

    def test_borrar_codigo_sensible_tambien_cuenta(self):
        (self.repo / "auth.py").unlink()
        self.assertTrue(self.bloquea())

    def test_lo_pendiente_no_se_olvida_al_cambiar_de_sesion(self):
        self.escribir("auth.py", "2")
        self.assertTrue(self.bloquea())
        self.hook("inicio", session_id="otra")
        self.assertIsNotNone(self.push())
        self.assertIn("SIN REVISIÓN", self.hook("puerta", session_id="otra")["systemMessage"])

    def test_lo_que_dejo_otra_sesion_interrumpida_se_avisa_y_no_se_da_por_revisado(self):
        self.escribir("auth.py", "2")
        self.hook("inicio", session_id="otra")
        self.assertIsNotNone(self.push())
        r = self.hook("puerta", session_id="otra")
        self.assertNotIn("decision", r)  # no lo cambió esta sesión: se avisa una vez, no se obliga
        self.assertIn("SIN REVISIÓN", r["systemMessage"])
        self.assertIsNone(self.hook("puerta", session_id="otra"))
        self.assertIsNotNone(self.push())
        self.assertTrue(self.bloquea())  # la sesión que lo cambió sí tiene que revisarlo

    def test_retocar_lo_pendiente_no_lo_da_por_revisado(self):
        self.escribir("auth.py", "2")
        self.assertTrue(self.bloquea())
        self.escribir("auth.py", "3")
        self.commit()
        self.hook("inicio", session_id="otra")
        self.assertIsNotNone(self.push())
        self.assertIn("SIN REVISIÓN", self.hook("puerta", session_id="otra")["systemMessage"])

    def test_lo_pendiente_en_un_worktree_sigue_pendiente_al_fusionar(self):
        principal = self.repo
        with tempfile.TemporaryDirectory() as d:
            self.git("worktree", "add", "-q", "-b", "f", f"{d}/w ñ")
            self.repo = Path(d).resolve() / "w ñ"
            self.hook("inicio", session_id="w")
            self.escribir("auth.py", "2")
            self.commit()
            self.assertTrue(self.bloquea(session_id="w"))
            self.repo = principal
            self.git("worktree", "remove", "--force", f"{d}/w ñ")
        self.git("merge", "-q", "f")
        self.hook("inicio", session_id="otra")
        self.assertIsNotNone(self.push())

    def remoto(self, contenido):
        """Deja en origin/main una versión de auth.py que hizo otra persona."""
        self.git("checkout", "-q", "-b", "ajena")
        self.escribir("auth.py", contenido)
        self.commit()
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "-q", "-")

    def test_traer_lo_ya_integrado_no_exige_revision(self):
        self.remoto("de otra persona")
        self.git("merge", "-q", "origin/main")
        self.assertIsNone(self.hook("puerta"))
        self.assertIsNone(self.push())

    def test_que_avance_la_rama_principal_no_exige_revision(self):
        self.remoto("de otra persona")
        self.git("merge", "-q", "origin/main")
        self.git("branch", "-D", "ajena")
        self.remoto("de otra persona, más tarde")  # como un git fetch
        self.assertIsNone(self.hook("puerta"))
        self.assertIsNone(self.push())
        self.git("checkout", "-q", "-b", "tarea")
        self.escribir("a.txt", "solo documentación")
        self.commit()
        self.hook("inicio", session_id="otra")
        self.assertIsNone(self.hook("puerta", session_id="otra"))
        self.assertIsNone(self.push())

    def test_mirar_la_rama_de_otro_avisa_pero_no_obliga(self):
        self.git("checkout", "-q", "-b", "ajena")
        self.escribir("auth.py", "de otra persona")
        self.commit()
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--amend", "-m", "x")
        self.git("checkout", "-q", "-")
        time.sleep(1.1)
        self.hook("inicio", session_id="otra")
        self.git("checkout", "-q", "ajena")
        r = self.hook("puerta", session_id="otra")
        self.assertNotIn("decision", r)
        self.assertIn("SIN REVISIÓN", r["systemMessage"])
        self.assertIsNotNone(self.push())
        self.escribir("auth.py", "de esta sesión")
        self.commit()
        self.assertTrue(self.bloquea(session_id="otra"))

    def test_traer_lo_que_otro_subio_a_una_rama_compartida(self):
        self.git("checkout", "-q", "-b", "f")
        self.git("config", "remote.origin.url", ".")
        self.git("config", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")
        self.git("config", "branch.f.remote", "origin")
        self.git("config", "branch.f.merge", "refs/heads/f")
        self.escribir("auth.py", "de otra persona")
        self.commit()
        self.git("update-ref", "refs/remotes/origin/f", "HEAD")  # como un git pull
        r = self.hook("puerta")
        self.assertNotIn("decision", r)
        self.assertIn("SIN REVISIÓN", r["systemMessage"])
        self.escribir("auth.py", "de esta sesión")
        self.commit()
        self.assertIsNotNone(self.push())
        self.git("update-ref", "refs/remotes/origin/f", "HEAD")  # subido con permiso
        self.assertTrue(self.bloquea())

    def test_confirmar_documentacion_en_la_rama_de_otro(self):
        self.git("checkout", "-q", "-b", "ajena")
        self.escribir("auth.py", "de otra persona")
        self.commit()
        self.git("checkout", "-q", "-")
        time.sleep(2.1)
        self.hook("inicio", session_id="otra")
        self.git("checkout", "-q", "ajena")
        self.escribir("a.txt", "documentación")
        self.commit()
        r = self.hook("puerta", session_id="otra")
        self.assertNotIn("decision", r)
        self.assertIn("SIN REVISIÓN", r["systemMessage"])

    def test_activar_el_control_y_confirmar_en_el_mismo_turno(self):
        config = json.loads((self.repo / ".fabrica/config.json").read_text())
        self.escribir("pagos.py", "1")
        self.escribir(".fabrica/config.json", json.dumps({**config, "sensible": ["*auth*.py", "pagos.py"]}))
        self.commit()
        self.assertTrue(self.bloquea())
        self.assertIsNotNone(self.push())

    def test_compactar_antes_de_ampliar_lo_sensible_no_da_por_revisado(self):
        config = json.loads((self.repo / ".fabrica/config.json").read_text())
        self.escribir("pagos.py", "1")
        self.commit()
        self.hook("inicio")
        self.escribir(".fabrica/config.json", json.dumps({**config, "sensible": ["*auth*.py", "pagos.py"]}))
        self.assertTrue(self.bloquea())

    def test_volver_a_definir_lo_sensible_no_borra_deuda(self):
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        config = json.loads((self.repo / ".fabrica/config.json").read_text())

        def definir(*patrones):
            self.escribir(".fabrica/config.json", json.dumps({**config, "sensible": patrones}))
        definir("*auth*.py", "pagos.py")
        self.escribir("pagos.py", "1")
        self.commit()
        self.assertTrue(self.bloquea())
        definir("auth.py")
        self.hook("inicio", session_id="otra")
        definir("auth.py", "pagos.py")
        self.assertIsNotNone(self.push())

    def test_activar_el_control_por_primera_vez_y_confirmar(self):
        import shutil
        shutil.rmtree(self.repo / ".git/fabrica")
        config = (self.repo / ".fabrica/config.json").read_text()
        self.escribir(".fabrica/config.json", "{}")
        self.commit()
        self.hook("inicio")
        self.escribir(".fabrica/config.json", config)
        self.escribir("auth.py", "2")
        self.commit()
        self.assertTrue(self.bloquea())

    def nuevo_repo(self, git=True):
        import shutil
        shutil.rmtree(self.repo / ".git")
        (self.repo / "auth.py").unlink()
        if git:
            self.git("init", "-q")

    def test_crear_el_repositorio_a_mitad_no_da_por_revisado(self):
        self.nuevo_repo(git=False)
        self.hook("inicio")
        self.escribir("auth.py", "1")
        self.git("init", "-q")
        self.commit()
        self.assertIn("SIN REVISIÓN", self.hook("puerta")["systemMessage"])
        self.assertIsNotNone(self.push())

    def test_sin_codigo_sensible_no_se_exige_nada(self):
        for git in (True, False):
            self.nuevo_repo(git)
            self.hook("inicio")
            if not git:
                self.git("init", "-q")
            for _ in range(2):
                self.assertIsNone(self.hook("puerta"))
                self.assertIsNone(self.hook("puerta", session_id="sin inicio"))
                self.assertIsNone(self.push())
                self.commit() if not self.git("log", "--all", "--oneline") else None
            self.escribir("auth.py", "1")
            self.assertTrue(self.bloquea())
            (self.repo / "auth.py").unlink()
            self.assertIsNone(self.hook("puerta"))
            self.escribir("auth.py", "1")

    def test_dos_definiciones_de_sensible_no_borran_deuda(self):
        config = json.loads((self.repo / ".fabrica/config.json").read_text())
        ampliada = json.dumps({**config, "sensible": ["*auth*.py", "pagos.py"]})
        self.escribir(".fabrica/config.json", ampliada)
        self.escribir("pagos.py", "1")
        self.commit()
        self.assertTrue(self.bloquea())
        self.escribir(".fabrica/config.json", json.dumps(config))
        self.hook("inicio", session_id="otra")
        self.escribir(".fabrica/config.json", ampliada)
        self.assertIsNotNone(self.push())
        self.assertIsNotNone(self.hook("puerta"))

    def test_codigo_versionado_que_tambien_esta_ignorado(self):
        self.escribir("src/auth.py", "1")
        self.commit()
        self.revisar()
        self.escribir(".gitignore", "src/")
        self.escribir("src/ignorado_auth.py", "x")
        self.assertIsNone(self.push())
        self.escribir("src/auth.py", "2")
        self.assertTrue(self.bloquea())
        self.revisar()
        self.assertIsNone(self.push())

    def test_estado_de_una_version_anterior(self):
        self.escribir("auth.py", "2")
        self.commit()
        (self.repo / ".git/fabrica/revisiones.json").write_text(json.dumps(
            {"aceptados": ["x"], "pendiente": "y", "en_curso": {"r": "abc"}}))
        self.assertIn("SIN REVISIÓN", self.hook("puerta")["systemMessage"])
        self.assertIn("sin revisión", self.push())

    def test_integrar_sin_revisar_no_borra_la_deuda(self):
        self.escribir("auth.py", "2")
        self.commit()
        self.assertIsNotNone(self.push())
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.assertTrue(self.bloquea())
        self.escribir("auth.py", "3")
        self.assertTrue(self.bloquea())
        self.commit()
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.assertIsNotNone(self.hook("puerta"))

    def test_un_estado_ilegible_no_apaga_los_controles(self):
        self.escribir("auth.py", "2")
        for roto in ("", '{"acep', "[]"):
            (self.repo / ".git/fabrica/revisiones.json").write_text(roto)
            self.assertIn("sin revisión", self.push(), roto)
            (self.repo / ".git/fabrica/revisiones.json").write_text(roto)
            self.assertTrue(self.bloquea(), roto)
        self.commit()
        (self.repo / ".git/fabrica/revisiones.json").write_text("")
        self.assertIn("sin revisión", self.push())
        self.git("update-ref", "refs/remotes/origin/main", "HEAD~1")
        (self.repo / ".git/fabrica/revisiones.json").write_text("")
        self.hook("inicio", session_id="otra")
        self.assertIn("sin revisión", self.push())

    @unittest.skipIf(sys.platform == "darwin", "macOS solo admite nombres UTF-8")
    def test_nombres_de_archivo_que_no_son_utf8(self):
        with open(os.fsencode(self.repo) + b"/a\xf1o_auth.py", "w") as f:
            f.write("1")
        self.assertIn("sin revisión", self.push())
        self.assertTrue(self.bloquea())
        self.revisar()
        self.assertIsNone(self.push())

    def test_si_no_se_puede_comprobar_se_pregunta(self):
        (self.repo / ".git/fabrica/revisiones.json").unlink()
        (self.repo / ".git/fabrica/revisiones.json").mkdir()
        self.assertIn("no se pudo comprobar", self.push())
        r = self.hook("guardia", tool_name="Bash", tool_input={"command": "git push --force"})
        self.assertIn("forzado", r["hookSpecificOutput"]["permissionDecisionReason"])

    def test_ampliar_lo_sensible_no_exige_revisar_lo_ya_confirmado(self):
        config = json.loads((self.repo / ".fabrica/config.json").read_text())
        self.escribir("pagos.py", "1")
        self.commit()
        self.hook("inicio", session_id="otra")
        self.escribir(".fabrica/config.json", json.dumps({**config, "sensible": ["*auth*.py", "pagos.py"]}))
        self.assertIsNone(self.hook("puerta"))
        self.escribir("pagos.py", "2")
        self.assertTrue(self.bloquea())

    def test_ampliar_lo_sensible_no_borra_la_deuda(self):
        config = json.loads((self.repo / ".fabrica/config.json").read_text())
        self.escribir("auth.py", "2")
        self.commit()
        self.escribir(".fabrica/config.json", json.dumps({**config, "sensible": ["*.py"]}))
        self.assertIsNotNone(self.push())

    def test_archivos_grandes_ajenos_no_frenan_la_guardia(self):
        with open(self.repo / "volcado.bin", "wb") as f:
            f.truncate(3_000_000_000)
        antes = time.monotonic()
        self.assertIsNone(self.push())
        self.assertLess(time.monotonic() - antes, 5)

    def test_un_fallo_en_las_pruebas_no_apaga_la_revision(self):
        config = json.loads((self.repo / ".fabrica/config.json").read_text())
        self.escribir(".fabrica/config.json", json.dumps({**config, "verificar": {"p": "true"}, "tiempo_max": "x"}))
        self.escribir("auth.py", "2")
        r = self.hook("puerta")
        self.assertEqual(r["decision"], "block")
        self.assertIn("error interno", r["systemMessage"])

    def test_retomar_o_compactar_no_da_por_revisado(self):
        self.escribir("auth.py", "2")
        self.hook("inicio")
        self.assertTrue(self.bloquea())

    def test_volver_a_la_version_original_no_exige_nada(self):
        self.escribir("auth.py", "2")
        self.assertTrue(self.bloquea())
        self.escribir("auth.py", "1")
        self.assertIsNone(self.hook("puerta"))

    def test_primero_las_pruebas_y_luego_la_revision(self):
        config = json.loads((self.repo / ".fabrica/config.json").read_text())
        self.escribir(".fabrica/config.json", json.dumps({**config, "verificar": {"p": "grep -q bien auth.py"}}))
        self.escribir("auth.py", "mal")
        self.assertIn("puerta de calidad", self.hook("puerta")["reason"])
        self.escribir("auth.py", "bien")
        self.escribir("tests/t.py", "1")
        self.assertIn("fabrica:revisor", self.hook("puerta", stop_hook_active=True)["reason"])
        self.revisar()
        self.assertFalse(self.bloquea())

    def test_en_rojo_y_sin_revision_avisa_de_ambas(self):
        self.escribir(".fabrica/config.json", json.dumps(
            {"sensible": ["*auth*.py"], "verificar": {"p": "false"}, "max_intentos": 0}))
        self.escribir("auth.py", "2")
        aviso = self.hook("puerta")["systemMessage"]
        self.assertIn("EN ROJO", aviso)
        self.assertIn("SIN REVISIÓN", aviso)

    def test_deja_registro_de_lo_que_detecta(self):
        self.escribir("auth.py", "2")
        self.hook("puerta")
        self.hook("puerta", stop_hook_active=True)
        self.revisar()
        config = json.loads((self.repo / ".fabrica/config.json").read_text())
        self.escribir(".fabrica/config.json", json.dumps({**config, "verificar": {"p": "false"}, "max_intentos": 1}))
        self.hook("puerta")
        self.hook("puerta", stop_hook_active=True)
        eventos = [json.loads(l)["evento"] for l in (self.repo / ".git/fabrica/registro.jsonl").read_text().splitlines()]
        self.assertEqual(eventos, ["revision exigida", "termina sin revision", "revision hecha",
                                   "pruebas en rojo", "termina en rojo"])
        herramienta = SCRIPT.parent.parent / "herramientas/registro.py"
        salida = subprocess.run([sys.executable, str(herramienta), str(self.repo)], capture_output=True, text=True)
        self.assertEqual((salida.returncode, salida.stderr), (0, ""))
        self.assertRegex(salida.stdout, r"\| \d{4}-\d\d-\d\d \| 1 \| 1 \| 1 \| 1 \| 1 \|")

    def test_registro_vacio_no_es_error(self):
        herramienta = SCRIPT.parent.parent / "herramientas/registro.py"
        salida = subprocess.run([sys.executable, str(herramienta), str(self.repo)], capture_output=True, text=True)
        self.assertEqual(salida.returncode, 0)
        self.assertIn("Sin registro", salida.stdout)

    def test_activar_la_fabrica_a_mitad_no_exige_revisar_lo_anterior(self):
        import shutil
        shutil.rmtree(self.repo / ".git/fabrica")
        self.assertIn("anterior", self.hook("puerta")["systemMessage"])  # no sabe quién lo hizo: avisa una vez
        self.assertIsNone(self.hook("puerta"))
        self.escribir("auth.py", "2")
        self.assertTrue(self.bloquea())
        (self.repo / "auth.py").unlink()
        self.assertTrue(self.bloquea())


if __name__ == "__main__":
    unittest.main()
