#!/usr/bin/env python3
"""Pipeline TikTok.  Uso:
  python tk.py produzir 2026-12-08        # narra + anima os roteiros do dia (ID opcional: só um)
  python tk.py agendar  2026-12-08        # envia e agenda no TikTok (Postiz)
  python tk.py agendar  2026-12-08 --teste  # mostra o que seria agendado, sem enviar
"""
import json
import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from tiktok import postiz, render, voz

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


def produzir(dia, so=None):
    caminho, videos = _roteiro(dia)
    pasta = os.path.join(RAIZ, "saida", dia)
    os.makedirs(pasta, exist_ok=True)
    for v in videos:
        if so and v["id"] != so:
            continue
        base = os.path.join(pasta, v["id"])
        mp3, mp4 = base + ".mp3", base + ".mp4"
        canal = CFG["canal"]
        marca = {"tipo": "marca", "t": canal, "sub": [x.upper() for x in CFG["slogan"]]}
        v = {**v, "selo": canal.upper(), "cenas": [
            {"fala": canal + ".", "limpo": True, "itens": [marca]}, *v["cenas"],
            {"fala": f"{canal}. {' '.join(CFG['slogan'])}", "limpo": True, "itens": [marca]}]}
        texto = " ".join(c["fala"] for c in v["cenas"])
        palavras = voz.narrar(texto, mp3, CFG["voz"])
        dur = render.duracao(mp3) + 0.5
        dados = render.linha_do_tempo(v, palavras, dur)
        _salvar(base + ".json", dados)
        render.filmar(base + ".json", base + ".mudo.mp4", CFG["video"]["fps"])
        musica = render.escolher_musica(v["id"], v.get("musica"))
        render.montar(base + ".mudo.mp4", mp3, mp4, CFG, dur, dados["impactos"], musica)
        os.remove(base + ".mudo.mp4")
        orig = next(x for x in videos if x["id"] == v["id"])
        orig["arquivo"], orig["duracao"] = os.path.relpath(mp4, RAIZ), round(dur, 1)
        orig["musica"] = os.path.basename(musica)[:-4] if musica else None
        print(f"OK {v['id']}  {dur:.1f}s  {len(v['cenas'])} cenas  -> {orig['arquivo']}")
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
        produzir(sys.argv[2], so=sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        agendar(sys.argv[2], teste="--teste" in sys.argv)
