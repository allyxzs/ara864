from . import core

PEDIDO_DEMO = {"marca": "Padaria Sol Nascente", "slogan": "pão quentinho toda manhã",
               "estilo": "marchinha"}


def relatorio_demo():
    j = core.gerar_jingle(PEDIDO_DEMO)
    wav = core.gerar_wav(j["melodia"])
    a = core.analisar_wav(wav)
    linhas = [
        "ARA 864 · Jingles — rádio de cozinha (demo fixa, offline)",
        j["resumo"], "",
        f"Tonalidade: {j['tonalidade']} · {j['bpm']} bpm · {j['descricao_estilo']}",
        "Sílabas: " + ", ".join(f"{c['palavra']}({c['silabas']})" for c in j["silabas"]), "",
        "Melodia do refrão (uma nota por sílaba):",
        "  " + " → ".join(f"{n['nome']}" for n in j["melodia"]),
        "  " + " · ".join(f"{n['frequencia']}Hz/{n['duracao']}s" for n in j["melodia"]), "",
        "Estrutura:",
    ]
    for s in j["estrutura"]:
        linhas.append(f"  {s['secao']:<16} {s['duracao']:>5}s  {s['letra']}")
    linhas += ["", f"WAV do refrão x2: {len(wav)} bytes, {a['amostras']} amostras @ {a['taxa']} Hz, "
                   f"{a['duracao']}s, pico {a['pico']} (PCM 16 bits gerado por código)"]
    return "\n".join(linhas) + "\n"
