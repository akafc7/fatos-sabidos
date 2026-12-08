"""Legendas estilo TikTok: 2-3 palavras por vez, palavra falada em destaque."""


def _cor_ass(hex_):
    h = hex_.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}&".upper()


def _tempo(s):
    s = max(0, s)
    h, m = int(s // 3600), int(s % 3600 // 60)
    return f"{h}:{m:02d}:{s % 60:05.2f}"


def agrupar(palavras, max_palavras=3, max_letras=16):
    grupos, atual = [], []
    for p in palavras:
        letras = sum(len(x["t"]) for x in atual) + len(p["t"])
        if atual and (len(atual) >= max_palavras or letras > max_letras):
            grupos.append(atual)
            atual = []
        atual.append(p)
        if p.get("pausa"):
            grupos.append(atual)
            atual = []
    if atual:
        grupos.append(atual)
    return grupos


def gerar_ass(palavras, caminho, cfg, largura=1080, altura=1920):
    destaque = _cor_ass(cfg["destaque"])
    branco = "&H00FFFFFF&"
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {largura}
PlayResY: {altura}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Fala,{cfg['fonte']},{cfg['tamanho']},{branco},{branco},&H00000000&,&H96000000&,0,0,0,0,100,100,0,0,1,7,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    linhas = []
    grupos = agrupar(palavras, cfg["max_palavras"], cfg["max_letras"])
    for gi, grupo in enumerate(grupos):
        prox = grupos[gi + 1][0]["ini"] if gi + 1 < len(grupos) else grupo[-1]["fim"] + 0.5
        fim_grupo = min(prox, grupo[-1]["fim"] + 0.45)
        for i, p in enumerate(grupo):
            ini = p["ini"]
            fim = grupo[i + 1]["ini"] if i + 1 < len(grupo) else fim_grupo
            partes = []
            for j, q in enumerate(grupo):
                t = q["t"].upper()
                partes.append(f"{{\\c{destaque}}}{t}{{\\c{branco}}}" if j == i else t)
            pop = "{\\fscx82\\fscy82\\t(0,90,\\fscx100\\fscy100)}" if i == 0 else ""
            linhas.append(f"Dialogue: 0,{_tempo(ini)},{_tempo(fim)},Fala,,0,0,0,,{pop}{' '.join(partes)}")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(cab + "\n".join(linhas) + "\n")
    return len(grupos)
