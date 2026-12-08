#!/usr/bin/env python3
"""Pipeline TikTok.  Uso:
  python tk.py produzir 2026-12-08        # narra + renderiza os roteiros do dia
  python tk.py agendar  2026-12-08        # envia e agenda no TikTok (Postiz)
  python tk.py agendar  2026-12-08 --teste  # mostra o que seria agendado, sem enviar
"""
import json
import os
import sys
import zlib
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from tiktok import legendas, postiz, render, voz

RAIZ = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(RAIZ, "config.json"), encoding="utf-8"))


def _roteiro(dia):
    caminho = os.path.join(RAIZ, "roteiros", f"{dia}.json")
    return caminho, json.load(open(caminho, encoding="utf-8"))


def _salvar(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
        f.write("\n")


def _texto_post(v):
    return f"{v['legenda']}\n\n{' '.join('#' + h.lstrip('#') for h in v['hashtags'])}"


def produzir(dia):
    caminho, videos = _roteiro(dia)
    pasta = os.path.join(RAIZ, "saida", dia)
    os.makedirs(pasta, exist_ok=True)
    paletas = list(CFG["paletas"])
    for i, v in enumerate(videos):
        base = os.path.join(pasta, v["id"])
        mp3, ass, mp4 = base + ".mp3", base + ".ass", base + ".mp4"
        palavras = voz.narrar(v["narracao"], mp3, CFG["voz"])
        legendas.gerar_ass(palavras, ass, CFG["legenda"], CFG["video"]["largura"], CFG["video"]["altura"])
        paleta = v.get("paleta") or paletas[(zlib.crc32(dia.encode()) + i) % len(paletas)]
        dur = render.renderar(mp3, ass, mp4, CFG, paleta, semente=zlib.crc32(v["id"].encode()) % 9999,
                              pasta_clipes=os.path.join(RAIZ, "assets", "clipes"))
        v["arquivo"] = os.path.relpath(mp4, RAIZ)
        v["duracao"] = round(dur, 1)
        print(f"OK {v['id']}  {dur:.1f}s  {len(palavras)} palavras  -> {v['arquivo']}")
    _salvar(caminho, videos)


def agendar(dia, teste=False):
    caminho, videos = _roteiro(dia)
    fuso = ZoneInfo(CFG["fuso"])
    canal = None if teste else postiz.canal_tiktok()
    for i, v in enumerate(videos):
        if v.get("post_id"):
            print(f"-- {v['id']} já agendado ({v['post_id']})")
            continue
        hora = v.get("horario") or CFG["horarios"][i % len(CFG["horarios"])]
        local = datetime.fromisoformat(f"{dia}T{hora}:00").replace(tzinfo=fuso)
        quando = local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        if teste:
            print(f"[teste] {v['id']} -> {local:%d/%m %H:%M} ({quando})\n{_texto_post(v)}\n")
            continue
        if local < datetime.now(fuso):
            print(f"!! {v['id']}: horário {hora} já passou, pulando")
            continue
        midia = postiz.enviar_video(os.path.join(RAIZ, v["arquivo"]))
        resp = postiz.agendar(canal["id"], midia, _texto_post(v), v["titulo"], quando, CFG["tiktok"])
        v["post_id"] = resp[0]["postId"]
        v["agendado_para"] = local.isoformat()
        _salvar(caminho, videos)
        print(f"OK {v['id']} agendado para {local:%d/%m %H:%M} (post {v['post_id']})")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("produzir", "agendar"):
        sys.exit(__doc__)
    if sys.argv[1] == "produzir":
        produzir(sys.argv[2])
    else:
        agendar(sys.argv[2], teste="--teste" in sys.argv)
