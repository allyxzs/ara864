from . import core
from .demo import PEDIDO_DEMO


def gerar_grafico():
    """Dial do rádio + piano-roll do refrão. Determinístico byte a byte."""
    j = core.gerar_jingle(PEDIDO_DEMO)
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 440" font-family="sans-serif">',
        '<rect width="920" height="440" fill="#F3E5CE"/>',
        f'<text x="36" y="50" font-size="27" font-weight="700" fill="#3A2A1A">“{j["slogan"]}”</text>',
        f'<text x="36" y="78" font-size="15" fill="#8A6F52">{j["marca"]} · {j["estilo"]} a {j["bpm"]} bpm · {j["tonalidade"]}</text>',
        '<rect x="36" y="104" width="848" height="54" rx="27" fill="#2E2118"/>',
    ]
    for i in range(21):  # escala do dial
        x = 66 + i * 39.4
        altura = 22 if i % 5 == 0 else 12
        partes.append(f'<line x1="{x:.1f}" y1="131" x2="{x:.1f}" y2="{131 - altura}" stroke="#E8C87E" stroke-width="2"/>')
    partes.append('<line x1="460" y1="108" x2="460" y2="154" stroke="#C0392B" stroke-width="4"/>')
    partes.append('<text x="460" y="184" text-anchor="middle" font-size="13" fill="#8A6F52">FM 98.6 — a estação do jingle</text>')
    cores = ["#C0392B", "#D98E2B", "#2E6E5E", "#7A4A21"]
    for i, n in enumerate(j["melodia"]):
        x = 56 + n["inicio"] * 210
        larg = max(30, n["duracao"] * 210)
        y = 330 - (n["midi"] - 58) * 7
        partes.append(f'<rect x="{x:.1f}" y="{y}" width="{larg:.1f}" height="17" rx="8" fill="{cores[i % 4]}"/>')
        partes.append(f'<text x="{x:.1f}" y="{y - 7}" font-size="13" fill="#5C4633">{n["nome"]}</text>')
        partes.append(f'<text x="{x:.1f}" y="382" font-size="12" fill="#8A6F52">{n["palavra"]}</text>')
    partes.append('<text x="36" y="420" font-size="14" fill="#8A6F52">uma nota por sílaba, última longa na tônica — gerado pelo próprio ara864</text></svg>')
    return "\n".join(partes) + "\n"
