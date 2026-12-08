"""Monta o vídeo final: animação (Chromium) + voz + trilha ambiente."""
import json
import os
import subprocess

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
        cenas.append({**c, "ini": max(0.0, ini - 0.08)})
        cursor += len(c["fala"]) + 1
    cenas[0]["ini"] = 0.0
    for a, b in zip(cenas, cenas[1:] + [{"ini": dur}]):
        a["fim"] = b["ini"]
    return {"dur": dur, "selo": video.get("selo", ""), "cidade": video.get("cidade", False), "cenas": cenas}


def filmar(dados_json, mudo, fps):
    subprocess.run(["node", os.path.join(AQUI, "animacao", "filmar.js"), dados_json, mudo, str(fps)], check=True)


def _trilha(dur, volume):
    """Pad grave sintetizado (sem direitos autorais): Ré menor, respiração lenta."""
    notas = [73.42, 110.0, 146.83, 174.61, 220.0]
    soma = "+".join(f"{0.22 if n < 150 else 0.1}*sin(2*PI*{n}*t)*(0.7+0.3*sin(2*PI*{0.05 + i * 0.023}*t))"
                    for i, n in enumerate(notas))
    return (f"aevalsrc='{soma}':s=44100:d={dur:.2f},lowpass=f=700,aecho=0.8:0.7:110|190:0.45|0.3,"
            f"afade=t=in:d=0.8,afade=t=out:st={max(0, dur - 1.0):.2f}:d=1.0,volume={volume}[mus]")


def montar(mudo, mp3, saida, cfg, dur):
    filtros = [_trilha(dur, cfg["musica"]["volume"]),
               "[1:a]loudnorm=I=-15:TP=-1.5:LRA=9,apad[voz];[voz][mus]amix=inputs=2:duration=shortest:normalize=0[a]"]
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", mudo, "-i", mp3,
                    "-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]", "-t", f"{dur:.2f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "6M", "-bufsize", "12M",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                    "-movflags", "+faststart", saida], check=True)
