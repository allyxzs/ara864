import argparse
import json
import sys

from . import __version__, core
from .demo import relatorio_demo
from .grafico import gerar_grafico
from .server import PORTA_PADRAO, servir


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara864",
        description="ARA 864 Jingles — músicas chiclete a partir do slogan, 100% local.")
    p.add_argument("--version", action="version", version=f"ARA 864 Jingles {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="dial + piano-roll do refrão em SVG")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="rádio de cozinha em 127.0.0.1:8640")
    s.add_argument("--porta", type=int, default=PORTA_PADRAO)
    j = sub.add_parser("jingle", help="gera o jingle de um pedido JSON")
    j.add_argument("pedido")
    j.add_argument("wav", nargs="?", help="grava o WAV do refrão repetido")
    args = p.parse_args(argv)
    try:
        if args.comando == "demo":
            sys.stdout.write(relatorio_demo())
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8") as f:
                f.write(gerar_grafico())
            print(f"gráfico gravado em {args.arquivo}")
        elif args.comando == "serve":
            servir(args.porta)
        elif args.comando == "jingle":
            with open(args.pedido, encoding="utf-8") as f:
                pedido = json.load(f)
            resultado = core.gerar_jingle(pedido)
            if args.wav:
                dados = core.gerar_wav(resultado["melodia"])
                with open(args.wav, "wb") as f:
                    f.write(dados)
                a = core.analisar_wav(dados)
                print(resultado["resumo"])
                print(f"WAV gravado em {args.wav}: {len(dados)} bytes, {a['duracao']}s "
                      f"@ {a['taxa']} Hz, pico {a['pico']}")
            else:
                print(json.dumps(resultado, ensure_ascii=False, indent=2))
        else:
            p.print_help()
    except (ValueError, OSError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
