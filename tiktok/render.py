"""Monta o vídeo vertical: fundo animado (ou clipe seu) + legendas + voz + trilha."""
import glob
import json
import os
import random
import subprocess


def duracao(arquivo):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", arquivo],
                       capture_output=True, text=True, check=True)
    return float(json.loads(r.stdout)["format"]["duration"])


def _fundo_gerado(cores, dur, L, A, fps, semente):
    c = [x.replace("#", "0x") for x in cores]
    return (f"gradients=s={L // 4}x{A // 4}:c0={c[0]}:c1={c[1]}:c2={c[2]}:c3={c[3]}:n=4:"
            f"speed=0.012:seed={semente}:r={fps}:d={dur:.2f},gblur=sigma=8,"
            f"scale={L}:{A}:flags=bicubic,eq=contrast=1.1:saturation=1.25:brightness=0.04,"
            f"vignette=PI/5[bg]")


def _trilha(dur, volume):
    """Pad ambiente sintetizado (sem direitos autorais): Lá menor com respiração lenta."""
    notas = [110.0, 164.81, 220.0, 261.63, 329.63]
    soma = "+".join(f"{0.2 if n < 200 else 0.12}*sin(2*PI*{n}*t)*(0.75+0.25*sin(2*PI*{0.07 + i * 0.03}*t))"
                    for i, n in enumerate(notas))
    return (f"aevalsrc='{soma}':s=44100:d={dur:.2f},lowpass=f=900,aecho=0.8:0.7:90|160:0.4|0.3,"
            f"afade=t=in:d=1.2,afade=t=out:st={max(0, dur - 1.2):.2f}:d=1.2,volume={volume}[mus]")


def renderar(mp3, ass, saida, cfg, paleta, semente=1, pasta_clipes="assets/clipes"):
    v = cfg["video"]
    L, A, fps = v["largura"], v["altura"], v["fps"]
    dur = duracao(mp3) + 0.7
    clipes = sorted(glob.glob(os.path.join(pasta_clipes, "*.mp4")))
    entradas, filtros = ["-i", mp3], []
    if clipes:  # usa um clipe seu como fundo, escurecido para a legenda ler bem
        clipe = random.Random(semente).choice(clipes)
        entradas += ["-stream_loop", "-1", "-i", clipe]
        filtros.append(f"[1:v]scale={L}:{A}:force_original_aspect_ratio=increase,crop={L}:{A},fps={fps},"
                       f"eq=brightness=-0.18:saturation=0.9,vignette=PI/3.8,trim=duration={dur:.2f}[bg]")
    else:
        filtros.append(_fundo_gerado(cfg["paletas"][paleta], dur, L, A, fps, semente))
    ass_esc = ass.replace("\\", "/").replace(":", "\\:")
    filtros.append(f"[bg]ass='{ass_esc}',drawbox=x=0:y=0:w=iw*t/{dur:.2f}:h=10:color=white@0.85:t=fill,"
                   f"fade=t=in:d=0.25,format=yuv420p[v]")
    filtros.append(_trilha(dur, cfg["musica"]["volume"]))
    filtros.append("[0:a]loudnorm=I=-15:TP=-1.5:LRA=9,apad[voz];[voz][mus]amix=inputs=2:duration=shortest:normalize=0[a]")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *entradas,
           "-filter_complex", ";".join(filtros), "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", saida]
    subprocess.run(cmd, check=True)
    return dur
