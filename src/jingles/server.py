import base64
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .demo import PEDIDO_DEMO
from .web import PAGINA

PORTA_PADRAO = 8640


class Manipulador(BaseHTTPRequestHandler):
    def _json(self, codigo, valor):
        corpo = json.dumps(valor, ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/":
            corpo = PAGINA.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara864", "porta": PORTA_PADRAO})
        elif self.path == "/api/demo":
            self._json(200, core.gerar_jingle(PEDIDO_DEMO))
        else:
            self._json(404, {"erro": "rota não encontrada"})

    def do_POST(self):
        if self.path != "/api/jingle":
            self._json(404, {"erro": "rota não encontrada"})
            return
        try:
            tamanho = min(int(self.headers.get("Content-Length", 0)), 1_000_000)
            pedido = json.loads(self.rfile.read(tamanho) or b"{}")
            j = core.gerar_jingle(pedido)
            j["wav_base64"] = base64.b64encode(core.gerar_wav(j["melodia"])).decode()
            self._json(200, j)
        except (ValueError, json.JSONDecodeError) as e:
            self._json(400, {"erro": str(e)})

    def log_message(self, *args):
        pass


def servir(porta=PORTA_PADRAO):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 864 · Jingles em http://127.0.0.1:{porta} (só local)")
    servidor.serve_forever()
