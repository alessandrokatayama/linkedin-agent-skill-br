"""Testes do pacote de paridade: versão consistente, plugin.json válido,
instaladores presentes e instalador .sh funcionando de verdade."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, RAIZ)

import li


def ler(*partes):
    with open(os.path.join(RAIZ, *partes), encoding="utf-8") as f:
        return f.read()


class TestVersaoConsistente(unittest.TestCase):
    def test_pyproject_plugin_e_changelog_mesma_versao(self):
        versao = li.versao()
        plugin = json.loads(ler(".claude-plugin", "plugin.json"))
        self.assertEqual(plugin["version"], versao)
        changelog = ler("CHANGELOG.md")
        primeira = re.search(r"^## (\d+\.\d+\.\d+)", changelog, re.M)
        self.assertIsNotNone(primeira)
        self.assertEqual(primeira.group(1), versao)

    def test_pyproject_requer_python_310(self):
        self.assertIn('requires-python = ">=3.10"', ler("pyproject.toml"))

    def test_plugin_json_campos_basicos(self):
        plugin = json.loads(ler(".claude-plugin", "plugin.json"))
        for campo in ("name", "description", "version", "repository"):
            self.assertIn(campo, plugin)


class TestInstaladoresExistem(unittest.TestCase):
    def test_arquivos_presentes(self):
        for nome in ("instalar.sh", "instalar.ps1", "li", "li.py", "li.bat"):
            self.assertTrue(os.path.exists(os.path.join(RAIZ, nome)), nome)

    def test_instaladores_preservam_perfil_e_fazem_backup(self):
        for nome in ("instalar.sh", "instalar.ps1"):
            texto = ler(nome)
            self.assertIn("perfil.yaml", texto, nome)
            self.assertIn("bak-", texto, nome)

    def test_ci_exemplo_fora_de_github_workflows(self):
        self.assertTrue(os.path.exists(
            os.path.join(RAIZ, "docs", "ci-workflow-exemplo.yml")))
        self.assertFalse(os.path.exists(
            os.path.join(RAIZ, ".github", "workflows")))


@unittest.skipUnless(shutil.which("sh"), "sh não disponível")
class TestInstalarSh(unittest.TestCase):
    def test_instala_preserva_perfil_e_cria_backup(self):
        with tempfile.TemporaryDirectory() as d:
            destino = os.path.join(d, "skills", "linkedin-agent-skill-br")
            os.makedirs(destino)
            with open(os.path.join(destino, "perfil.yaml"), "w",
                      encoding="utf-8") as f:
                f.write("autor:\n  nome: \"Perfil de Teste\"\n")
            resultado = subprocess.run(
                ["sh", os.path.join(RAIZ, "instalar.sh"), destino],
                capture_output=True, text=True)
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            # Skill instalada
            self.assertTrue(os.path.exists(os.path.join(destino, "SKILL.md")))
            self.assertTrue(os.path.exists(os.path.join(destino, "li.py")))
            # perfil.yaml do usuário preservado, não sobrescrito
            with open(os.path.join(destino, "perfil.yaml"),
                      encoding="utf-8") as f:
                self.assertIn("Perfil de Teste", f.read())
            # Backup da instalação anterior criado ao lado
            backups = [n for n in os.listdir(os.path.dirname(destino))
                       if ".bak-" in n]
            self.assertEqual(len(backups), 1)
            # li executável após instalação
            self.assertTrue(os.access(os.path.join(destino, "li"), os.X_OK))

    def test_instala_do_zero_sem_perfil(self):
        with tempfile.TemporaryDirectory() as d:
            destino = os.path.join(d, "nova-skill")
            resultado = subprocess.run(
                ["sh", os.path.join(RAIZ, "instalar.sh"), destino],
                capture_output=True, text=True)
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            self.assertIn("perfil.example.yaml", resultado.stdout)


if __name__ == "__main__":
    unittest.main()
