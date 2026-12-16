import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import arte
import calendario
import metricas
import nicho
import verificar


class TestCalendario(unittest.TestCase):
    def test_dias_uteis_pula_fim_de_semana(self):
        # 2026-12-18 é sexta; próximo dia útil é segunda 2026-12-21
        r = calendario.gerar(date(2026, 12, 18), ["A", "B"])
        self.assertEqual([x["data"] for x in r], ["2026-12-18", "2026-12-21"])

    def test_tema_repetido_rejeitado(self):
        with self.assertRaises(ValueError):
            calendario.gerar(date(2026, 12, 21), ["A", "A"])

    def test_dias_configuraveis(self):
        r = calendario.gerar(date(2026, 12, 19), ["A"], dias_semana=(5,))
        self.assertEqual(r[0]["data"], "2026-12-19")  # sábado


class TestMetricas(unittest.TestCase):
    def test_engajamento_por_1000(self):
        reg = {"impressoes": 2000, "reacoes": 30, "comentarios": 10,
               "compartilhamentos": 5, "salvamentos": 5}
        self.assertEqual(metricas.engajamento_por_1000(reg), 25.0)

    def test_sem_impressoes_retorna_none(self):
        self.assertIsNone(metricas.engajamento_por_1000({"impressoes": None}))

    def test_ranking_sem_metrica_vai_ao_fim(self):
        regs = [{"post": "a", "comentarios": None},
                {"post": "b", "comentarios": 3},
                {"post": "c", "comentarios": 9}]
        self.assertEqual([r["post"] for r in metricas.ranking(regs)],
                         ["c", "b", "a"])

    def test_registrar_e_carregar_json_e_csv(self):
        with tempfile.TemporaryDirectory() as d:
            for nome in ("m.json", "m.csv"):
                caminho = os.path.join(d, nome)
                metricas.registrar(caminho, {"post": "p1", "impressoes": 100,
                                             "comentarios": 2})
                dados = metricas.carregar(caminho)
                self.assertEqual(dados[0]["post"], "p1")
                self.assertEqual(dados[0]["comentarios"], 2)


class TestVerificar(unittest.TestCase):
    def test_bait_detectado(self):
        texto = ("Comente SIM para receber o material completo que preparei "
                 "para você hoje, com todos os detalhes do processo inteiro.")
        self.assertTrue(any("bait" in a for a in verificar.verificar(texto)))

    def test_hashtags_e_link(self):
        texto = ("Veja em https://exemplo.com o passo a passo completo do "
                 "método que uso todos os dias no trabalho com a equipe. "
                 "#a #b #c #d")
        alertas = verificar.verificar(texto)
        self.assertTrue(any("hashtags" in a for a in alertas))
        self.assertTrue(any("link" in a for a in alertas))

    def test_numero_sem_fonte(self):
        texto = ("Isso aumenta o resultado em 40% para qualquer empresa que "
                 "aplicar o método do jeito certo, sem exceção nenhuma.")
        self.assertTrue(any("sem fonte" in a for a in verificar.verificar(texto)))

    def test_texto_limpo_sem_alertas(self):
        texto = ("Aprendi do jeito difícil que processo sem dono não anda. "
                 "Quando defini responsável, limite e checagem, a rotina "
                 "mudou de verdade e o retrabalho caiu semana após semana. "
                 "Qual processo mais pesa na sua rotina hoje? #gestao")
        self.assertEqual(verificar.verificar(texto), [])


class TestNicho(unittest.TestCase):
    def test_adicionar_listar_e_duplicado(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "nicho.json")
            nicho.adicionar(caminho, "Tema X", "contra-hype", "estudo Y, 2026")
            self.assertEqual(len(nicho.carregar(caminho)), 1)
            with self.assertRaises(ValueError):
                nicho.adicionar(caminho, "tema x")


class TestArte(unittest.TestCase):
    def test_posicao_invalida(self):
        try:
            arte.compor_logo("a.png", "l.png", "s.png", posicao="meio")
            self.fail("deveria rejeitar posição inválida ou faltar Pillow")
        except (ValueError, RuntimeError):
            pass

    def test_compor_quando_pillow_disponivel(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow não instalado")
        with tempfile.TemporaryDirectory() as d:
            base = os.path.join(d, "arte.png")
            logo = os.path.join(d, "logo.png")
            saida = os.path.join(d, "saida.png")
            Image.new("RGB", (400, 500), (10, 31, 68)).save(base)
            Image.new("RGBA", (100, 50), (255, 196, 0, 255)).save(logo)
            arte.compor_logo(base, logo, saida)
            self.assertTrue(os.path.exists(saida))
            self.assertEqual(Image.open(saida).size, (400, 500))


if __name__ == "__main__":
    unittest.main()
