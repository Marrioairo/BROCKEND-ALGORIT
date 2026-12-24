import json
import os
import re
import subprocess
import sys
import tempfile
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

    def test_borrar_codigo_sensible_tambien_cuenta(self):
        (self.repo / "auth.py").unlink()
        self.assertTrue(self.bloquea())

    def test_lo_pendiente_no_se_olvida_al_cambiar_de_sesion(self):
        self.escribir("auth.py", "2")
        self.assertTrue(self.bloquea())
        self.hook("inicio", session_id="otra")
        self.assertIsNotNone(self.push())
        self.assertIn("SIN REVISIÓN", self.hook("puerta", session_id="otra")["systemMessage"])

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
        self.assertIsNone(self.hook("puerta"))
        self.escribir("auth.py", "2")
        self.assertTrue(self.bloquea())


if __name__ == "__main__":
    unittest.main()
