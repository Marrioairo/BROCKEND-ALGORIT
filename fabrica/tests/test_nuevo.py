import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "herramientas/nuevo.py"


class Nuevo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name).resolve()

    def crear(self, nombre, destino="web", **env):
        return subprocess.run([sys.executable, str(SCRIPT), nombre, str(self.dir / destino)], capture_output=True, text=True,
                              env={**os.environ, "GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": "x@x",
                                   "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@x", **env})

    def test_crea_un_proyecto_con_su_nombre_y_su_primer_commit(self):
        r = self.crear("tienda-sol")
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        web = self.dir / "web"
        self.assertEqual(json.loads((web / "package.json").read_text())["name"], "tienda-sol")
        bloqueo = json.loads((web / "package-lock.json").read_text())
        self.assertEqual((bloqueo["name"], bloqueo["packages"][""]["name"]), ("tienda-sol", "tienda-sol"))
        self.assertIn('"name": "tienda-sol"', (web / "wrangler.json").read_text())
        self.assertIn("features/", (web / "AGENTS.md").read_text())
        git = lambda *a: subprocess.run(["git", *a], cwd=web, capture_output=True, text=True).stdout
        self.assertEqual((git("status", "--porcelain"), git("branch", "--show-current")), ("", "main\n"))
        seguidos = git("ls-files").split("\n")
        self.assertIn(".github/workflows/auditoria.yml", seguidos)
        self.assertIn("features/aviso.feature", seguidos)
        self.assertFalse([s for s in seguidos if s.startswith(("node_modules", "dist"))])

    def test_no_pisa_nada_ni_acepta_nombres_raros(self):
        (self.dir / "web").mkdir()
        self.assertNotEqual(self.crear("tienda").returncode, 0)
        self.assertEqual(list((self.dir / "web").iterdir()), [])
        for malo in ("", "-x", "Tienda", "a/b", "../x", "a b", "x" * 60, "a\n", "a-"):
            self.assertNotEqual(self.crear(malo, "otra").returncode, 0, malo)
            self.assertFalse((self.dir / "otra").exists())


if __name__ == "__main__":
    unittest.main()
