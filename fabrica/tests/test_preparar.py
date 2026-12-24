import fnmatch
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "herramientas/preparar.py"


class Preparar(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name)

    def escribir(self, ruta, texto=""):
        destino = self.raiz / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")

    def correr(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), str(self.raiz), *args],
                              capture_output=True, text=True)

    def leer(self, ruta):
        return json.loads((self.raiz / ruta).read_text(encoding="utf-8"))

    def test_en_una_subcarpeta_del_repositorio_para_sin_cambiar_nada(self):
        subprocess.run(["git", "init", "-q", str(self.raiz)], check=True)
        self.escribir("back/go.mod")
        r = subprocess.run([sys.executable, str(SCRIPT), str(self.raiz / "back"), "--publico"],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("raíz", r.stderr)
        self.assertFalse((self.raiz / "back/.fabrica").exists())
        self.assertEqual(self.correr("--perfil", "go").returncode, 0)

    def test_detecta_proyecto_mixto(self):
        self.escribir("Cargo.toml")
        self.escribir("legado/SALDO.CBL")
        self.escribir("copias de/x.cpy")
        self.escribir("node_modules/x/y.cob")
        self.assertEqual(self.correr().returncode, 0)
        verificar = self.leer(".fabrica/config.json")["verificar"]
        self.assertEqual(set(verificar), {"rust-formato", "rust-lint", "rust-pruebas", "cobol-sintaxis"})
        self.assertIn("-I 'copias de'", verificar["cobol-sintaxis"])
        self.assertIn("Bash(cargo test:*)", self.leer(".claude/settings.json")["permissions"]["allow"])

    def test_conserva_lo_existente_y_es_repetible(self):
        self.escribir("go.mod")
        self.escribir(".fabrica/config.json", '{"verificar": {"mio": "true"}}')
        self.escribir(".claude/settings.json", json.dumps(
            {"model": "x", "enabledPlugins": {"fabrica@brockend": False},
             "permissions": {"allow": ["Read"], "defaultMode": "plan"}}))
        self.correr("--autonomo")
        primero = self.leer(".claude/settings.json")
        self.correr("--autonomo")
        self.assertEqual(primero, self.leer(".claude/settings.json"))
        self.assertEqual(self.leer(".fabrica/config.json"), {"verificar": {"mio": "true"}})
        self.assertEqual((primero["model"], primero["permissions"]["defaultMode"]), ("x", "plan"))
        self.assertFalse(primero["enabledPlugins"]["fabrica@brockend"])
        self.assertIn("Read", primero["permissions"]["allow"])

    def test_proyecto_de_equipo_solo_se_revisa(self):
        self.escribir("go.mod")
        self.assertEqual(self.correr("--revision", "--publico").returncode, 0)
        config = self.leer(".fabrica/config.json")
        self.assertEqual((config["modo"], config["publico"]), ("revision", True))
        self.assertEqual(self.leer(".claude/settings.json")["permissions"]["allow"], [])

    def test_revision_no_necesita_reconocer_la_tecnologia(self):
        self.assertEqual(self.correr("--revision").returncode, 0)

    def test_avisa_si_no_puede_aplicar_el_modo(self):
        self.escribir("go.mod")
        self.escribir(".fabrica/config.json", "{}")
        self.assertIn("añade", self.correr("--revision").stdout)
        self.assertEqual(self.leer(".fabrica/config.json"), {})

    def test_propone_que_codigo_es_sensible(self):
        self.escribir("go.mod")
        self.correr()
        sensible = self.leer(".fabrica/config.json")["sensible"]
        self.assertTrue(any(fnmatch.fnmatch("internal/auth/clave.go", p) for p in sensible))
        self.assertFalse(any(fnmatch.fnmatch("internal/suma.go", p) for p in sensible))

    def test_node_solo_usa_scripts_reales(self):
        self.escribir("package.json", json.dumps({"scripts": {
            "lint": "eslint .", "test": 'echo "Error: no test specified" && exit 1'}}))
        self.correr()
        self.assertEqual(self.leer(".fabrica/config.json")["verificar"], {"node-lint": "npm run -s lint"})

    def test_no_deja_nada_a_medias_si_falla(self):
        self.assertNotEqual(self.correr().returncode, 0)
        self.escribir("go.mod")
        self.escribir(".claude/settings.json", "{roto")
        self.assertIn("no se cambió nada", self.correr().stderr)
        self.assertFalse((self.raiz / ".fabrica").exists())


if __name__ == "__main__":
    unittest.main()
