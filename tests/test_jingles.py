import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from jingles import core
from jingles.demo import PEDIDO_DEMO, relatorio_demo
from jingles.grafico import gerar_grafico
from jingles.server import Manipulador


class TestSilabas(unittest.TestCase):
    def test_contagem(self):
        s = core.silabas("pão quentinho toda manhã")
        self.assertEqual([c["silabas"] for c in s], [1, 3, 2, 2])

    def test_uma_nota_por_silaba(self):
        j = core.gerar_jingle(PEDIDO_DEMO)
        self.assertEqual(len(j["melodia"]), j["total_silabas"])

    def test_ultima_nota_longa_na_tonica(self):
        j = core.gerar_jingle(PEDIDO_DEMO)
        ultima, primeira = j["melodia"][-1], j["melodia"][0]
        self.assertEqual(ultima["midi"], primeira["midi"])  # pousa na tônica
        self.assertGreater(ultima["duracao"], j["melodia"][-2]["duracao"])


class TestJingle(unittest.TestCase):
    def test_deterministico(self):
        self.assertEqual(core.gerar_jingle(PEDIDO_DEMO), core.gerar_jingle(PEDIDO_DEMO))

    def test_estrutura_com_refrao_repetido(self):
        j = core.gerar_jingle(PEDIDO_DEMO)
        secoes = [s["secao"] for s in j["estrutura"]]
        self.assertEqual(secoes, ["abertura", "verso", "refrão", "refrão (repete)", "assinatura"])
        self.assertAlmostEqual(j["duracao_total"], sum(s["duracao"] for s in j["estrutura"]), places=2)

    def test_estilo_muda_bpm_e_ritmo(self):
        lenta = core.gerar_jingle({**PEDIDO_DEMO, "estilo": "bossa"})
        rapida = core.gerar_jingle({**PEDIDO_DEMO, "estilo": "forro"})
        self.assertLess(lenta["bpm"], rapida["bpm"])
        self.assertGreater(lenta["duracao_total"], rapida["duracao_total"])

    def test_validacao(self):
        for pedido in ({"marca": "X", "slogan": ""}, {"marca": "", "slogan": "oi"},
                       {"marca": "X", "slogan": "oi", "estilo": "funk"},
                       {"marca": "X", "slogan": "oi", "bpm": 300}):
            with self.assertRaises(ValueError):
                core.gerar_jingle(pedido)


class TestWav(unittest.TestCase):
    def test_wav_valido_sem_clipar(self):
        j = core.gerar_jingle(PEDIDO_DEMO)
        dados = core.gerar_wav(j["melodia"])
        a = core.analisar_wav(dados)
        self.assertEqual(a["taxa"], 22050)
        self.assertGreater(a["pico"], 0.5)
        self.assertLessEqual(a["pico"], 0.83)
        frase = max(n["inicio"] + n["duracao"] for n in j["melodia"])
        self.assertAlmostEqual(a["duracao"], frase * 2 + 0.1, delta=0.05)

    def test_wav_deterministico(self):
        j = core.gerar_jingle(PEDIDO_DEMO)
        self.assertEqual(core.gerar_wav(j["melodia"]), core.gerar_wav(j["melodia"]))


class TestDemoGraficoServidor(unittest.TestCase):
    def test_demo_e_grafico_deterministicos(self):
        self.assertEqual(relatorio_demo(), relatorio_demo())
        self.assertIn("Padaria Sol Nascente", relatorio_demo())
        self.assertEqual(gerar_grafico(), gerar_grafico())
        self.assertTrue(gerar_grafico().startswith("<svg"))

    def test_servidor(self):
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        porta = servidor.server_address[1]
        fio = threading.Thread(target=servidor.serve_forever, daemon=True)
        fio.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/health") as r:
                self.assertEqual(json.load(r), {"ok": True, "agente": "ara864", "porta": 8640})
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/demo") as r:
                self.assertEqual(json.load(r)["marca"], "Padaria Sol Nascente")
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/") as r:
                self.assertIn("rádio", r.read().decode())
            pedido = urllib.request.Request(
                f"http://127.0.0.1:{porta}/api/jingle",
                data=json.dumps({"marca": "Oficina Prisma", "slogan": "seu carro novo de novo",
                                 "estilo": "pop"}).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(pedido) as r:
                j = json.load(r)
            self.assertIn("wav_base64", j)
            self.assertEqual(len(j["melodia"]), j["total_silabas"])
        finally:
            servidor.shutdown()


if __name__ == "__main__":
    unittest.main()
