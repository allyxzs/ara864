# ARA 864 · Jingles

![demo](assets/demo.gif)

![logo](assets/logo.svg)

**O rádio da cozinha sintoniza o slogan e devolve a música chiclete.**

Jingles procedurais 100% locais e privados (Python, só biblioteca padrão,
zero dependências, sem nuvem). O slogan é quebrado em sílabas, cada sílaba
vira uma nota da pentatônica (contorno derivado da marca e do slogan), o
ritmo segue o estilo — marchinha, pop, bossa ou forró — e o refrão repete
com a última nota longa pousando na tônica: é assim que gruda. Sai a
estrutura completa (abertura, verso, refrão x2, assinatura) e o WAV do
refrão gerado pelo próprio código, em PCM 16 bits.

![print do rádio de cozinha](assets/print.png)

![dial e piano-roll do refrão](assets/grafico.svg)

## O que faz

- **Sílabas do slogan** contadas por grupos vocálicos do português
  (pão(1) quen-ti-nho(3) to-da(2) ma-nhã(2)) — uma nota para cada sílaba,
  para a letra caber na melodia sem tropeçar.
- **Melodia determinística**: mesma marca e slogan, mesmo jingle, sempre;
  respiro na quinta a cada quatro sílabas e pouso final na tônica.
- **Estilos com ritmo próprio**: marchinha 132 bpm, pop 112 com síncope,
  bossa 96 espaçada, forró 140 apressado (BPM ajustável de 50 a 200).
- **Estrutura de jingle de verdade**: abertura com o nome da marca, verso,
  refrão repetido e assinatura final, com duração de cada seção.
- **WAV por código**: refrão repetido duas vezes, harmônicos + baixo uma
  oitava abaixo, normalizado sem clipar, pronto para tocar e baixar.

## Exemplo conferido (demo fixa e offline)

```text
ARA 864 · Jingles — rádio de cozinha (demo fixa, offline)
Padaria Sol Nascente: “pão quentinho toda manhã” vira refrão de 8 notas (8 sílabas) em marchinha a 132 bpm — jingle completo de 17.14s.

Tonalidade: C4 maior (pentatônica) · 132 bpm · carnaval de rua, tudo no tempo
Sílabas: pão(1), quentinho(3), toda(2), manhã(2)

Melodia do refrão (uma nota por sílaba):
  C4 → G4 → A4 → G4 → D4 → G4 → A4 → C4
  261.63Hz/0.455s · 392.0Hz/0.455s · 440.0Hz/0.455s · 392.0Hz/0.455s · 293.66Hz/0.455s · 392.0Hz/0.455s · 440.0Hz/0.455s · 261.63Hz/0.91s

Estrutura:
  abertura           1.0s  (sino da marca) Padaria Sol Nascente!
  verso             5.91s  Padaria Sol Nascente chegou pra ficar, / quem prova não quer mais largar
  refrão           4.092s  pão quentinho toda manhã
  refrão (repete)  4.092s  pão quentinho toda manhã
  assinatura       2.046s  Padaria Sol Nascente — pão quentinho toda manhã

WAV do refrão x2: 365368 bytes, 182662 amostras @ 22050 Hz, 8.284s, pico 0.82 (PCM 16 bits gerado por código)
```

## Como rodar

```sh
./bin/ara864 demo                                   # Padaria Sol Nascente
./bin/ara864 jingle exemplo/jingle.json             # jingle em JSON
./bin/ara864 jingle exemplo/jingle.json jingle.wav  # + WAV do refrão x2
./bin/ara864 grafico assets/grafico.svg             # dial + piano-roll
./bin/ara864 serve                                  # rádio em http://127.0.0.1:8640
make check                                          # testes + diffs
```

Requer Python 3.10+. Sem `pip install`: é só biblioteca padrão.

## API local (127.0.0.1:8640)

- `GET /api/health` → `{"ok":true,"agente":"ara864","porta":8640}`
- `GET /api/demo` → jingle da Padaria Sol Nascente
- `POST /api/jingle` com `{"marca","slogan","estilo","bpm"?}` → sílabas,
  melodia, estrutura e `wav_base64` do refrão repetido

## Testes

`python3 -m unittest discover -s tests` cobre contagem de sílabas, uma nota
por sílaba, pouso na tônica, estrutura e durações, efeito do estilo,
validação, WAV válido/sem clipar e determinístico, demo/gráfico e o servidor
(health/demo/POST/página). `make check` confere ainda o gráfico byte a byte
e roda demo e exemplo.

## Privacidade

Tudo roda na sua máquina: o servidor escuta só em `127.0.0.1`, sem rede
externa, sem CDN e sem telemetria. O slogan não sai da cozinha.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
