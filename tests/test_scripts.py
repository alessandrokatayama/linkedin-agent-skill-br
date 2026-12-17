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


# ---------------------------------------------------------------------------
# Casos de borda (pacote de paridade v0.2.0)
# ---------------------------------------------------------------------------

TEXTO_LONGO = (
    "Aprendi do jeito difícil que processo sem dono não anda. Quando defini "
    "responsável, limite e checagem, a rotina mudou de verdade e o retrabalho "
    "caiu semana após semana, sem trocar sistema nenhum da empresa. "
)


class TestCalendarioBorda(unittest.TestCase):
    def test_inicio_no_domingo_vai_para_segunda(self):
        # 2026-12-20 é domingo
        r = calendario.gerar(date(2026, 12, 20), ["A"])
        self.assertEqual(r[0]["data"], "2026-12-21")

    def test_sem_temas_rejeitado(self):
        with self.assertRaises(ValueError):
            calendario.gerar(date(2026, 12, 21), [])
        with self.assertRaises(ValueError):
            calendario.gerar(date(2026, 12, 21), ["", "  "])

    def test_sem_dias_rejeitado(self):
        with self.assertRaises(ValueError):
            calendario.gerar(date(2026, 12, 21), ["A"], dias_semana=())

    def test_dia_fora_do_intervalo_rejeitado(self):
        with self.assertRaises(ValueError):
            calendario.gerar(date(2026, 12, 21), ["A"], dias_semana=(7,))
        with self.assertRaises(ValueError):
            calendario.gerar(date(2026, 12, 21), ["A"], dias_semana=(-1,))

    def test_hora_invalida_rejeitada(self):
        for hora in ("25:00", "11h", "11:60", ""):
            with self.assertRaises(ValueError):
                calendario.gerar(date(2026, 12, 21), ["A"], hora=hora)

    def test_hora_personalizada_preservada(self):
        r = calendario.gerar(date(2026, 12, 21), ["A"], hora="08:30")
        self.assertEqual(r[0]["hora"], "08:30")

    def test_feriado_e_pulado(self):
        # 2026-12-25 é sexta; como feriado, o post vai para segunda 28
        r = calendario.gerar(date(2026, 12, 25), ["A"],
                             feriados=[date(2026, 12, 25)])
        self.assertEqual(r[0]["data"], "2026-12-28")

    def test_feriado_no_meio_do_ciclo(self):
        r = calendario.gerar(date(2026, 12, 24), ["A", "B"],
                             feriados=[date(2026, 12, 25)])
        self.assertEqual([x["data"] for x in r],
                         ["2026-12-24", "2026-12-28"])

    def test_temas_com_espacos_sao_limpos(self):
        r = calendario.gerar(date(2026, 12, 21), ["  A  ", "B"])
        self.assertEqual([x["tema"] for x in r], ["A", "B"])

    def test_ciclo_longo_so_dias_uteis(self):
        temas = [f"T{i}" for i in range(10)]
        r = calendario.gerar(date(2026, 12, 21), temas)
        for x in r:
            self.assertLess(date.fromisoformat(x["data"]).weekday(), 5)
        self.assertEqual(len({x["data"] for x in r}), 10)


class TestMetricasBorda(unittest.TestCase):
    def test_impressoes_zero_retorna_none(self):
        self.assertIsNone(metricas.engajamento_por_1000(
            {"impressoes": 0, "reacoes": 5}))

    def test_sem_campos_de_engajamento(self):
        self.assertEqual(metricas.engajamento_por_1000({"impressoes": 1000}),
                         0.0)

    def test_campos_none_contam_zero(self):
        reg = {"impressoes": 1000, "reacoes": None, "comentarios": 4,
               "compartilhamentos": None, "salvamentos": None}
        self.assertEqual(metricas.engajamento_por_1000(reg), 4.0)

    def test_ranking_empate_mantem_ordem(self):
        regs = [{"post": "a", "comentarios": 5},
                {"post": "b", "comentarios": 5},
                {"post": "c", "comentarios": 1}]
        self.assertEqual([r["post"] for r in metricas.ranking(regs)],
                         ["a", "b", "c"])

    def test_ranking_chave_alternativa(self):
        regs = [{"post": "a", "impressoes": 10},
                {"post": "b", "impressoes": 99}]
        self.assertEqual(
            [r["post"] for r in metricas.ranking(regs, "impressoes")],
            ["b", "a"])

    def test_ranking_lista_vazia(self):
        self.assertEqual(metricas.ranking([]), [])

    def test_registrar_extensao_invalida(self):
        with self.assertRaises(ValueError):
            metricas.registrar("metricas.txt", {"post": "p"})

    def test_csv_acrescenta_sem_repetir_cabecalho(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "m.csv")
            metricas.registrar(caminho, {"post": "p1", "comentarios": 1})
            metricas.registrar(caminho, {"post": "p2", "comentarios": 2})
            with open(caminho, encoding="utf-8") as f:
                linhas = f.read().strip().splitlines()
            self.assertEqual(len(linhas), 3)  # cabeçalho + 2 registros
            self.assertEqual(len(metricas.carregar(caminho)), 2)

    def test_csv_campo_vazio_vira_none_e_float_vira_int(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "m.csv")
            with open(caminho, "w", encoding="utf-8") as f:
                f.write("post,data,formato,tema,impressoes,reacoes,"
                        "comentarios,compartilhamentos,salvamentos,cliques\n")
                f.write("p1,2026-12-21,imagem,X,1200.0,,3,,,\n")
            dados = metricas.carregar(caminho)
            self.assertEqual(dados[0]["impressoes"], 1200)
            self.assertIsNone(dados[0]["reacoes"])
            self.assertEqual(dados[0]["comentarios"], 3)

    def test_json_acrescenta_em_lista_existente(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "m.json")
            metricas.registrar(caminho, {"post": "p1"})
            metricas.registrar(caminho, {"post": "p2"})
            self.assertEqual([r["post"] for r in metricas.carregar(caminho)],
                             ["p1", "p2"])


class TestVerificarBorda(unittest.TestCase):
    def _tem_bait(self, texto):
        return any("bait" in a for a in verificar.verificar(texto))

    def test_bait_eu_quero(self):
        self.assertTrue(self._tem_bait(
            TEXTO_LONGO + "Comente EU QUERO para receber o guia."))

    def test_bait_comenta_para_receber(self):
        self.assertTrue(self._tem_bait(
            TEXTO_LONGO + "Comenta aqui embaixo para receber o material."))

    def test_bait_digite_nos_comentarios(self):
        self.assertTrue(self._tem_bait(
            TEXTO_LONGO + "Digite SIM nos comentários."))

    def test_bait_responda_letra(self):
        self.assertTrue(self._tem_bait(
            TEXTO_LONGO + "Responda só a letra da sua opção."))

    def test_bait_responda_a_b_ou_c(self):
        self.assertTrue(self._tem_bait(
            TEXTO_LONGO + "Responda A, B ou C."))

    def test_bait_curte_e_compartilha(self):
        self.assertTrue(self._tem_bait(
            TEXTO_LONGO + "Curte e compartilha para ajudar."))

    def test_bait_marque_amigos(self):
        self.assertTrue(self._tem_bait(
            TEXTO_LONGO + "Marque 3 amigos que precisam ver isso."))

    def test_pergunta_de_experiencia_nao_e_bait(self):
        texto = TEXTO_LONGO + "Qual processo mais pesa na sua rotina hoje?"
        self.assertFalse(self._tem_bait(texto))
        self.assertEqual(verificar.verificar(texto), [])

    def test_hashtags_no_limite_ok(self):
        texto = TEXTO_LONGO + "#gestao #processos"
        self.assertEqual(verificar.verificar(texto), [])

    def test_hashtags_limite_configuravel(self):
        texto = TEXTO_LONGO + "#a #b #c"
        self.assertEqual(verificar.verificar(texto, max_hashtags=3), [])
        self.assertTrue(verificar.verificar(texto, max_hashtags=1))

    def test_link_www_detectado(self):
        texto = TEXTO_LONGO + "Veja em www.exemplo.com"
        self.assertTrue(any("link" in a
                            for a in verificar.verificar(texto)))

    def test_numero_com_fonte_ok(self):
        texto = (TEXTO_LONGO +
                 "Segundo estudo de 2026, o ganho médio foi de 40%.")
        self.assertEqual(verificar.verificar(texto), [])

    def test_multiplicador_sem_fonte(self):
        texto = TEXTO_LONGO + "Isso rende 3x mais que o método antigo."
        self.assertTrue(any("sem fonte" in a
                            for a in verificar.verificar(texto)))

    def test_texto_curto_alerta(self):
        self.assertTrue(any("curto" in a
                            for a in verificar.verificar("Oi, tudo bem?")))

    def test_varios_alertas_acumulam(self):
        texto = "Comente SIM para receber https://exemplo.com #a #b #c #d"
        alertas = verificar.verificar(texto)
        self.assertGreaterEqual(len(alertas), 3)


class TestNichoBorda(unittest.TestCase):
    def test_carregar_inexistente_retorna_vazio(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(nicho.carregar(os.path.join(d, "x.json")), [])

    def test_tema_vazio_rejeitado(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                nicho.adicionar(os.path.join(d, "n.json"), "   ")

    def test_tipo_invalido_rejeitado(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                nicho.adicionar(os.path.join(d, "n.json"), "X",
                                tipo="outro")

    def test_mesmo_tema_tipos_diferentes_ok(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "n.json")
            nicho.adicionar(caminho, "Automação", tipo="tema")
            nicho.adicionar(caminho, "Automação", tipo="lacuna")
            self.assertEqual(len(nicho.carregar(caminho)), 2)

    def test_buscar_por_trecho_sem_caixa(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "n.json")
            nicho.adicionar(caminho, "Automação no financeiro",
                            "contra-hype", "estudo Y")
            nicho.adicionar(caminho, "Atendimento com IA")
            self.assertEqual(len(nicho.buscar(caminho, "AUTOMAÇÃO")), 1)
            self.assertEqual(len(nicho.buscar(caminho, "contra")), 1)
            self.assertEqual(len(nicho.buscar(caminho, "nada")), 0)

    def test_buscar_termo_vazio_rejeitado(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                nicho.buscar(os.path.join(d, "n.json"), " ")

    def test_remover_existente_e_inexistente(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "n.json")
            nicho.adicionar(caminho, "Tema X")
            self.assertTrue(nicho.remover(caminho, "tema x"))
            self.assertEqual(nicho.carregar(caminho), [])
            self.assertFalse(nicho.remover(caminho, "Tema X"))


class TestArteBorda(unittest.TestCase):
    def test_escala_invalida_rejeitada_sem_pillow(self):
        for escala in (0, -0.1, 1.5):
            with self.assertRaises(ValueError):
                arte.compor_logo("a.png", "l.png", "s.png", escala=escala)

    def test_margem_invalida_rejeitada(self):
        with self.assertRaises(ValueError):
            arte.compor_logo("a.png", "l.png", "s.png", margem=0.9)

    def test_posicao_invalida_e_valueerror(self):
        # Validação acontece antes da exigência do Pillow.
        with self.assertRaises(ValueError):
            arte.compor_logo("a.png", "l.png", "s.png", posicao="meio")

    def test_todas_posicoes_com_pillow(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow não instalado")
        with tempfile.TemporaryDirectory() as d:
            base = os.path.join(d, "arte.png")
            logo = os.path.join(d, "logo.png")
            Image.new("RGB", (400, 500), (10, 31, 68)).save(base)
            Image.new("RGBA", (100, 50), (255, 196, 0, 255)).save(logo)
            for posicao in arte.POSICOES:
                saida = os.path.join(d, f"saida-{posicao}.png")
                arte.compor_logo(base, logo, saida, posicao=posicao)
                self.assertEqual(Image.open(saida).size, (400, 500))
