import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import li


def rodar(argv):
    saida, erro = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
        codigo = li.main(argv)
    return codigo, saida.getvalue(), erro.getvalue()


class TestLi(unittest.TestCase):
    def test_ajuda(self):
        for argv in ([], ["ajuda"], ["--help"], ["-h"]):
            codigo, saida, _ = rodar(argv)
            self.assertEqual(codigo, 0)
            self.assertIn("calendario", saida)

    def test_versao(self):
        for argv in (["versao"], ["--version"]):
            codigo, saida, _ = rodar(argv)
            self.assertEqual(codigo, 0)
            self.assertIn("linkedin-agent-skill-br", saida)
            self.assertIn(li.versao(), saida)

    def test_versao_vem_do_pyproject(self):
        self.assertRegex(li.versao(), r"^\d+\.\d+\.\d+$")

    def test_subcomando_invalido(self):
        codigo, _, erro = rodar(["postar-tudo"])
        self.assertEqual(codigo, 2)
        self.assertIn("desconhecido", erro)

    def test_delega_calendario(self):
        codigo, saida, _ = rodar(
            ["calendario", "--inicio", "2026-12-21", "--temas", "A,B"])
        self.assertEqual(codigo, 0)
        dados = json.loads(saida)
        self.assertEqual([d["data"] for d in dados],
                         ["2026-12-21", "2026-12-22"])

    def test_delega_verificar_ok_e_alerta(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "post.txt")
            with open(caminho, "w", encoding="utf-8") as f:
                f.write("Comente SIM para receber o material completo.")
            codigo, saida, _ = rodar(["verificar", caminho])
            self.assertEqual(codigo, 1)
            self.assertIn("bait", saida)

    def test_delega_nicho_e_metricas(self):
        with tempfile.TemporaryDirectory() as d:
            nicho_json = os.path.join(d, "nicho.json")
            codigo, _, _ = rodar(["nicho", "adicionar", "--arquivo",
                                  nicho_json, "--tema", "Tema X"])
            self.assertEqual(codigo, 0)
            codigo, saida, _ = rodar(["nicho", "listar", "--arquivo",
                                      nicho_json])
            self.assertEqual(codigo, 0)
            self.assertIn("Tema X", saida)

            metricas_json = os.path.join(d, "metricas.json")
            with open(metricas_json, "w", encoding="utf-8") as f:
                json.dump([{"post": "p1", "comentarios": 3,
                            "impressoes": 1000, "reacoes": 7}], f)
            codigo, saida, _ = rodar(["metricas", "ranking", metricas_json])
            self.assertEqual(codigo, 0)
            self.assertIn("p1", saida)

    def test_ajuda_de_subcomando(self):
        codigo, saida, _ = rodar(["calendario", "--help"])
        self.assertEqual(codigo, 0)
        self.assertIn("--inicio", saida)


if __name__ == "__main__":
    unittest.main()
