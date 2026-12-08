"""Narração com Edge TTS (gratuito) + tempos palavra a palavra."""
import asyncio
import os
import subprocess

import edge_tts

PONTUACAO = ".,!?;:…"


async def _sintetizar(texto, mp3, voz):
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    com = edge_tts.Communicate(
        texto, voz["nome"], rate=voz.get("velocidade", "+0%"),
        pitch=voz.get("tom", "+0Hz"), proxy=proxy, boundary="WordBoundary",
    )
    palavras = []
    with open(mp3, "wb") as f:
        async for parte in com.stream():
            if parte["type"] == "audio":
                f.write(parte["data"])
            elif parte["type"] == "WordBoundary":
                ini = parte["offset"] / 1e7
                palavras.append({"t": parte["text"], "ini": ini, "fim": ini + parte["duration"] / 1e7})
    return palavras


def _marcar_pontuacao(texto, palavras):
    """Descobre, no texto original, se cada palavra é seguida de pontuação."""
    baixo, cursor = texto.lower(), 0
    for p in palavras:
        i = baixo.find(p["t"].lower(), cursor)
        p["pausa"] = False
        if i < 0:
            continue
        p["pos"] = i
        cursor = i + len(p["t"])
        p["pausa"] = cursor < len(texto) and texto[cursor] in PONTUACAO
    return palavras


def _cortar_pausas(mp3, palavras, limite=0.16, antes=0.04, depois=0.09):
    """Corte seco: remove o silêncio entre frases e reajusta o tempo de cada palavra."""
    trechos = [[max(0, palavras[0]["ini"] - antes), palavras[0]["fim"] + depois, [palavras[0]]]]
    for p in palavras[1:]:
        if p["ini"] - antes - trechos[-1][1] > limite - antes - depois:
            trechos.append([p["ini"] - antes, p["fim"] + depois, [p]])
        else:
            trechos[-1][1] = p["fim"] + depois
            trechos[-1][2].append(p)
    filtros, pos = [], 0.0
    for k, (ini, fim, ps) in enumerate(trechos):
        filtros.append(f"[0:a]atrim={ini:.3f}:{fim:.3f},asetpts=PTS-STARTPTS,"
                       f"afade=t=in:d=0.012,afade=t=out:st={fim - ini - 0.02:.3f}:d=0.02[s{k}]")
        for p in ps:
            p["ini"], p["fim"] = p["ini"] - ini + pos, p["fim"] - ini + pos
        pos += fim - ini
    filtros.append("".join(f"[s{k}]" for k in range(len(trechos))) + f"concat=n={len(trechos)}:v=0:a=1[a]")
    tmp = mp3 + ".bruto.mp3"
    os.replace(mp3, tmp)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-filter_complex", ";".join(filtros),
                    "-map", "[a]", "-c:a", "libmp3lame", "-q:a", "2", mp3], check=True)
    os.remove(tmp)
    return palavras


def narrar(texto, mp3, voz):
    for tentativa in range(3):
        try:
            palavras = asyncio.run(_sintetizar(texto, mp3, voz))
            if palavras and os.path.getsize(mp3) > 0:
                return _cortar_pausas(mp3, _marcar_pontuacao(texto, palavras))
        except Exception as e:  # rede instável: tenta de novo
            erro = e
        else:
            erro = RuntimeError("narração vazia")
    raise RuntimeError(f"Falha na narração: {erro}")
