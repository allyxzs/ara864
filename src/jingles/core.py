"""Núcleo: slogan -> sílabas -> melodia pentatônica -> estrutura -> WAV.

Tudo determinístico e offline, só biblioteca padrão. O WAV é PCM 16 bits
mono sintetizado por código (harmônicos + envelope), sem dependências.
"""
import hashlib
import io
import math
import re
import struct
import unicodedata
import wave

TAXA = 22050
NOMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
ESTILOS = {
    "marchinha": {"bpm": 132, "ritmo": [1, 1, 1, 1], "descricao": "carnaval de rua, tudo no tempo"},
    "pop": {"bpm": 112, "ritmo": [1, 0.5, 0.5, 1, 1], "descricao": "refrão de rádio, síncope leve"},
    "bossa": {"bpm": 96, "ritmo": [1.5, 0.5, 1, 1], "descricao": "violão macio, respiro entre frases"},
    "forro": {"bpm": 140, "ritmo": [0.5, 0.5, 1, 1, 1], "descricao": "sanfona apressada, pé no chão"},
}


def _sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def silabas(texto):
    """Conta grupos vocálicos por palavra (aproximação honesta p/ pt-BR)."""
    resultado = []
    for palavra in re.findall(r"[A-Za-zÀ-ÿ']+", texto):
        limpa = _sem_acento(palavra.lower())
        grupos = re.findall(r"[aeiou]+", limpa)
        resultado.append({"palavra": palavra, "silabas": max(1, len(grupos))})
    return resultado


def _hash(texto):
    return int(hashlib.sha256(_sem_acento(texto.lower().strip()).encode()).hexdigest()[:8], 16)


def midi_para_hz(midi):
    return round(440 * 2 ** ((midi - 69) / 12), 2)


def nome_nota(midi):
    return f"{NOMES[midi % 12]}{midi // 12 - 1}"


def validar(pedido):
    if not str(pedido.get("slogan", "")).strip():
        raise ValueError("slogan é obrigatório")
    if not str(pedido.get("marca", "")).strip():
        raise ValueError("marca é obrigatória")
    estilo = pedido.get("estilo", "pop")
    if estilo not in ESTILOS:
        raise ValueError(f"estilo {estilo!r} inválido (use {', '.join(ESTILOS)})")
    bpm = pedido.get("bpm")
    if bpm is not None and not (50 <= int(bpm) <= 200):
        raise ValueError("bpm deve ficar entre 50 e 200")


def _melodia(pedido, transposicao=0):
    """Uma nota por sílaba do slogan, pentatônica maior, contorno do hash."""
    h = _hash(pedido["slogan"] + pedido["marca"])
    tonica = 60 + (h % 5)  # C4..E4
    graus_escala = [0, 2, 4, 7, 9, 12]
    estilo = ESTILOS[pedido.get("estilo", "pop")]
    bpm = int(pedido.get("bpm") or estilo["bpm"])
    batida = 60 / bpm
    notas, t, i = [], 0.0, 0
    for item in silabas(pedido["slogan"]):
        for _ in range(item["silabas"]):
            grau = graus_escala[(h >> (i % 24)) % len(graus_escala)] if i else 0
            if i and i % 4 == 3:
                grau = 7  # respiro na quinta a cada 4 sílabas
            dur_batidas = estilo["ritmo"][i % len(estilo["ritmo"])]
            midi = tonica + grau + transposicao
            notas.append({
                "silaba": i + 1, "palavra": item["palavra"], "nome": nome_nota(midi),
                "midi": midi, "frequencia": midi_para_hz(midi),
                "inicio": round(t, 3), "duracao": round(dur_batidas * batida, 3),
                "batidas": dur_batidas,
            })
            t += dur_batidas * batida
            i += 1
    if notas:  # última nota longa, pousando na tônica: o "chiclete" gruda
        notas[-1]["midi"] = tonica + transposicao
        notas[-1]["nome"] = nome_nota(notas[-1]["midi"])
        notas[-1]["frequencia"] = midi_para_hz(notas[-1]["midi"])
        notas[-1]["duracao"] = round(notas[-1]["duracao"] * 2, 3)
    return notas, tonica, bpm


def gerar_jingle(pedido):
    validar(pedido)
    estilo = pedido.get("estilo", "pop")
    notas, tonica, bpm = _melodia(pedido)
    dur_frase = round(max(n["inicio"] + n["duracao"] for n in notas), 3)
    verso_notas, _, _ = _melodia({**pedido, "slogan": f"{pedido['marca']} chegou pra ficar"})
    estrutura = [
        {"secao": "abertura", "letra": f"(sino da marca) {pedido['marca']}!", "duracao": 1.0},
        {"secao": "verso", "letra": f"{pedido['marca']} chegou pra ficar, / quem prova não quer mais largar",
         "duracao": round(max(n["inicio"] + n["duracao"] for n in verso_notas), 3)},
        {"secao": "refrão", "letra": pedido["slogan"], "duracao": dur_frase},
        {"secao": "refrão (repete)", "letra": pedido["slogan"], "duracao": dur_frase},
        {"secao": "assinatura", "letra": f"{pedido['marca']} — {pedido['slogan']}", "duracao": round(dur_frase / 2, 3)},
    ]
    total = round(sum(s["duracao"] for s in estrutura), 3)
    contagem = silabas(pedido["slogan"])
    return {
        "marca": pedido["marca"], "slogan": pedido["slogan"], "estilo": estilo,
        "descricao_estilo": ESTILOS[estilo]["descricao"], "bpm": bpm,
        "tonalidade": f"{nome_nota(tonica)} maior (pentatônica)",
        "silabas": contagem, "total_silabas": sum(c["silabas"] for c in contagem),
        "melodia": notas, "estrutura": estrutura, "duracao_total": total,
        "resumo": (f"{pedido['marca']}: “{pedido['slogan']}” vira refrão de "
                   f"{len(notas)} notas ({sum(c['silabas'] for c in contagem)} sílabas) em "
                   f"{estilo} a {bpm} bpm — jingle completo de {total}s."),
    }


def gerar_wav(notas, repeticoes=2, taxa=TAXA):
    """Refrão repetido (o chiclete) em PCM 16 bits, com baixo na tônica."""
    frase = max(n["inicio"] + n["duracao"] for n in notas)
    total = int((frase * repeticoes + 0.1) * taxa)
    amostras = [0.0] * total
    harmonicos = [1.0, 0.45, 0.18, 0.06]
    for rep in range(repeticoes):
        desloc = rep * frase
        for nota in notas:
            ini = int((desloc + nota["inicio"]) * taxa)
            comp = int(nota["duracao"] * taxa)
            for i in range(comp):
                if ini + i >= total:
                    break
                t = i / taxa
                envelope = min(1.0, i / (taxa * 0.01)) * math.exp(-2.4 * i / comp)
                v = sum(amp * math.sin(2 * math.pi * nota["frequencia"] * (k + 1) * t)
                        for k, amp in enumerate(harmonicos))
                baixo = 0.35 * math.sin(2 * math.pi * (nota["frequencia"] / 2) * t)
                amostras[ini + i] += (v + baixo) * envelope
    pico = max((abs(v) for v in amostras), default=0) or 1.0
    ganho = 0.82 / pico
    quadros = b"".join(struct.pack("<h", int(max(-1, min(1, v * ganho)) * 32767)) for v in amostras)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(taxa)
        w.writeframes(quadros)
    return buf.getvalue()


def analisar_wav(dados):
    with wave.open(io.BytesIO(dados), "rb") as w:
        taxa, quadros = w.getframerate(), w.getnframes()
        bruto = w.readframes(quadros)
    valores = struct.unpack(f"<{quadros}h", bruto)
    pico = max((abs(v) for v in valores), default=0) / 32767
    return {"taxa": taxa, "amostras": quadros, "duracao": round(quadros / taxa, 3),
            "pico": round(pico, 3)}
