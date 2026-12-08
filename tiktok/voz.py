"""Narração com Edge TTS (gratuito) + tempos palavra a palavra."""
import asyncio
import os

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


def narrar(texto, mp3, voz):
    for tentativa in range(3):
        try:
            palavras = asyncio.run(_sintetizar(texto, mp3, voz))
            if palavras and os.path.getsize(mp3) > 0:
                return _marcar_pontuacao(texto, palavras)
        except Exception as e:  # rede instável: tenta de novo
            erro = e
        else:
            erro = RuntimeError("narração vazia")
    raise RuntimeError(f"Falha na narração: {erro}")
