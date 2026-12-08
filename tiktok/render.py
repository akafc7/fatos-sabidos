"""Monta o vídeo final: animação (Chromium) + voz + trilha ambiente."""
import glob
import json
import os
import subprocess
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))


def duracao(arquivo):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", arquivo],
                       capture_output=True, text=True, check=True)
    return float(json.loads(r.stdout)["format"]["duration"])


def linha_do_tempo(video, palavras, dur):
    """Cada cena começa quando a primeira palavra da sua fala é dita."""
    cenas, cursor = [], 0
    for c in video["cenas"]:
        ini = next((p["ini"] for p in palavras if p.get("pos", -1) >= cursor), dur)
        cenas.append({**c, "ini": max(0.0, ini - 0.04)})
        cursor += len(c["fala"]) + 1
    cenas[0]["ini"] = 0.0
    for a, b in zip(cenas, cenas[1:] + [{"ini": dur}]):
        a["fim"] = b["ini"]
    return {"dur": dur, "selo": video.get("selo", ""),
            "impactos": [round(c["ini"], 2) for c in cenas if any(i["tipo"] in ("marca", "banner", "grande") for i in c.get("itens", []))], "cidade": video.get("cidade", False), "cenas": cenas}


def filmar(dados_json, mudo, fps):
    subprocess.run(["node", os.path.join(AQUI, "animacao", "filmar.js"), dados_json, mudo, str(fps)], check=True)


def _trilha(dur, volume):
    """Pad grave sintetizado (sem direitos autorais): Ré menor, respiração lenta."""
    notas = [73.42, 110.0, 146.83, 174.61, 220.0]
    soma = "+".join(f"{0.22 if n < 150 else 0.1}*sin(2*PI*{n}*t)*(0.7+0.3*sin(2*PI*{0.05 + i * 0.023}*t))"
                    for i, n in enumerate(notas))
    return (f"aevalsrc='{soma}':s=44100:d={dur:.2f},lowpass=f=700,aecho=0.8:0.7:110|190:0.45|0.3,"
            f"afade=t=in:d=0.8,afade=t=out:st={max(0, dur - 1.0):.2f}:d=1.0,volume={volume}[mus]")


def escolher_musica(video_id, pedido=None):
    """Faixa pedida no roteiro ("musica": "thunder") ou rodízio estável pelo id do vídeo."""
    faixas = sorted(glob.glob(os.path.join(AQUI, "..", "assets", "musicas", "*.mp3")))
    if not faixas:
        return None
    if pedido:
        for f in faixas:
            if os.path.basename(f) == pedido + ".mp3":
                return f
    return faixas[zlib.crc32(video_id.encode()) % len(faixas)]


def montar(mudo, mp3, saida, cfg, dur, impactos=(), musica=None):
    vol = cfg["musica"]["volume"]
    entradas = ["-i", mudo, "-i", mp3]
    filtros = ["[1:a]highpass=f=70,bass=g=3:f=120,treble=g=2:f=3200,"
               "acompressor=threshold=-22dB:ratio=4:attack=5:release=80:makeup=4,"
               "loudnorm=I=-13:TP=-1.0:LRA=6,apad,asplit[voz][guia]"]
    if musica:  # batida real: pula a introdução, baixa sozinha quando a voz entra
        entradas += ["-stream_loop", "-1", "-ss", str(cfg["musica"].get("inicio", 10)), "-i", musica]
        filtros.append(f"[2:a]atrim=duration={dur:.2f},loudnorm=I=-16:TP=-2,volume={vol},afade=t=in:d=0.3,"
                       f"afade=t=out:st={max(0, dur - 1.0):.2f}:d=1.0[mbruta];"
                       f"[mbruta][guia]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=250[mus]")
    else:
        filtros.append(_trilha(dur, vol))
        filtros.append("[guia]anullsink")
    golpes = "+".join(f"0.9*sin(2*PI*(46+40*exp(-9*(t-{t:.2f})))*(t-{t:.2f}))*exp(-5*(t-{t:.2f}))*gt(t,{t:.2f})"
                      for t in impactos) or "0"
    filtros.append(f"aevalsrc='{golpes}':s=44100:d={dur:.2f},volume=0.45[gol]")
    filtros.append("[voz][mus][gol]amix=inputs=3:duration=shortest:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *entradas,
                    "-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]", "-t", f"{dur:.2f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "6M", "-bufsize", "12M",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                    "-movflags", "+faststart", saida], check=True)
