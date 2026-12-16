import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from pensamento_critico import core  # noqa: E402
from pensamento_critico.cli import main  # noqa: E402
from pensamento_critico.server import fazer_handler  # noqa: E402


class TestCatalogoEDetector(unittest.TestCase):
    def test_catalogo_completo(self):
        cat = core.catalogo()
        self.assertEqual(len(cat), 12)
        for f in cat:
            for campo in ("id", "nome", "descricao", "exemplo",
                          "como_responder", "gatilhos"):
                self.assertTrue(f[campo], (f["id"], campo))
        self.assertEqual(len({f["id"] for f in cat}), 12)

    def test_detecta_falsa_dicotomia_e_popularidade(self):
        r = core.detectar("Ou você está com a gente, ou está contra a gente. "
                          "Todo mundo está comprando!")
        ids = [f["id"] for f in r["falacias_provaveis"]]
        self.assertIn("falsa_dicotomia", ids)
        self.assertIn("apelo_popularidade", ids)
        self.assertEqual(r["risco"], 55)

    def test_sem_gatilho_risco_zero(self):
        r = core.detectar("O relatório foi publicado em março com a metodologia.")
        self.assertEqual(r["falacias_provaveis"], [])
        self.assertEqual(r["risco"], 0)

    def test_mais_sinais_maior_score_e_ordenado(self):
        r = core.detectar("Ninguém provou que não funciona; não há prova contra.")
        self.assertEqual(r["falacias_provaveis"][0]["id"], "apelo_ignorancia")
        self.assertEqual(r["falacias_provaveis"][0]["score"], 80)

    def test_texto_vazio_erro(self):
        with self.assertRaises(core.ErroAnalise):
            core.detectar("   ")


class TestEvidencia(unittest.TestCase):
    def test_nota_maxima(self):
        ev = {c[0]: True for c in core.CRITERIOS}
        ev["corroboracao"] = 2
        r = core.avaliar_evidencia(ev)
        self.assertEqual(r["nota"], 100)
        self.assertEqual(r["veredito"], "bem sustentada")
        self.assertEqual(r["faltando"], [])

    def test_nota_zero(self):
        r = core.avaliar_evidencia({})
        self.assertEqual(r["nota"], 0)
        self.assertIn("insuficiente", r["veredito"])
        self.assertEqual(len(r["faltando"]), len(core.CRITERIOS))

    def test_corroboracao_parcial_e_teto(self):
        self.assertEqual(core.avaliar_evidencia({"corroboracao": 1})["nota"], 10)
        self.assertEqual(core.avaliar_evidencia({"corroboracao": 9})["nota"], 20)
        self.assertEqual(core.avaliar_evidencia({"corroboracao": True})["nota"], 20)

    def test_vereditos_intermediarios(self):
        r = core.avaliar_evidencia({"fonte_identificavel": True,
                                    "fonte_primaria": True,
                                    "data_publicacao": True})
        self.assertEqual((r["nota"], r["veredito"]), (45, "fracamente sustentada"))

    def test_evidencia_invalida(self):
        with self.assertRaises(core.ErroAnalise):
            core.avaliar_evidencia("não é objeto")


class TestQuizEAnalise(unittest.TestCase):
    def test_quiz_deterministico(self):
        self.assertEqual(core.quiz(), core.quiz())
        q = core.quiz()
        self.assertEqual(q["total"], 6)
        for p in q["perguntas"]:
            self.assertEqual(len(p["opcoes"]), 3)
            self.assertIn(p["correta"], [o["id"] for o in p["opcoes"]])

    def test_corrigir_quiz_tudo_certo_e_errado(self):
        certas = [p["correta"] for p in core.quiz()["perguntas"]]
        self.assertEqual(core.corrigir_quiz(certas)["acertos"], 6)
        self.assertEqual(core.corrigir_quiz(certas)["percentual"], 100)
        self.assertEqual(core.corrigir_quiz(["x"] * 6)["acertos"], 0)
        self.assertEqual(core.corrigir_quiz([])["acertos"], 0)

    def test_analisar_lote(self):
        r = core.analisar({"afirmacoes": [
            {"texto": "Todo mundo sabe que é verdade.",
             "evidencia": {"fonte_identificavel": True}}]})
        self.assertEqual(r["total_afirmacoes"], 1)
        self.assertEqual(r["com_sinais_de_falacia"], 1)
        self.assertEqual(r["nota_media_evidencia"], 20.0)

    def test_analisar_texto_unico_e_erros(self):
        r = core.analisar({"texto": "Pense nas crianças!"})
        self.assertEqual(r["resultados"][0]["falacias_provaveis"][0]["id"],
                         "apelo_emocao")
        with self.assertRaises(core.ErroAnalise):
            core.analisar({"afirmacoes": []})
        with self.assertRaises(core.ErroAnalise):
            core.analisar({"afirmacoes": [{"evidencia": {}}]})

    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        d = core.demo()
        self.assertEqual(d["data_referencia"], "2026-12-16")
        self.assertEqual(d["total_afirmacoes"], 3)
        self.assertEqual(d["catalogo_total"], 12)
        notas = [r["evidencia"]["nota"] for r in d["resultados"]]
        self.assertEqual(notas, [0, 100, 30])

    def test_grafico_deterministico(self):
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        self.assertIn("evidência 100/100", core.grafico_svg())
        self.assertTrue(core.grafico_svg().startswith("<svg"))

    def test_cli_version_e_desconhecido(self):
        self.assertEqual(main(["--version"]), 0)
        self.assertEqual(main(["nada"]), 2)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, rota, corpo):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{rota}",
            data=json.dumps(corpo).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara166", "porta": 1660})

    def test_pagina(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Pensamento", corpo)
        self.assertIn("Quiz: que falácia é essa?", corpo)
        self.assertIn("Checklist de checagem", corpo)

    def test_demo_catalogo_quiz(self):
        _, demo = self._get("/api/demo")
        self.assertEqual(json.loads(demo)["total_afirmacoes"], 3)
        _, cat = self._get("/api/catalogo")
        self.assertEqual(len(json.loads(cat)["falacias"]), 12)
        _, quiz = self._get("/api/quiz")
        self.assertEqual(json.loads(quiz)["total"], 6)

    def test_post_analisar_e_quiz(self):
        status, d = self._post("/api/analisar", {
            "texto": "Ninguém provou que não funciona, então funciona.",
            "evidencia": {"fonte_identificavel": True, "corroboracao": 1}})
        self.assertEqual(status, 200)
        self.assertEqual(d["resultados"][0]["evidencia"]["nota"], 30)
        certas = [p["correta"] for p in core.quiz()["perguntas"]]
        _, q = self._post("/api/quiz", {"respostas": certas})
        self.assertEqual(q["acertos"], 6)

    def test_post_invalido_400_e_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._post("/api/analisar", {"texto": ""})
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/api/nada")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
