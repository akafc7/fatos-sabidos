"""Agendamento no TikTok via API pública do Postiz."""
import os

import requests

BASE = os.environ.get("POSTIZ_URL", "https://api.postiz.com/public/v1")


def _cabecalho():
    # Em sessões na nuvem a chave é injetada pelo proxy; localmente use POSTIZ_API_KEY.
    return {"Authorization": os.environ.get("POSTIZ_API_KEY", "injetada-pelo-proxy")}


def _ok(r):
    if not r.ok:
        raise RuntimeError(f"Postiz {r.request.method} {r.url} -> {r.status_code}: {r.text[:300]}")
    return r.json()


def canal_tiktok():
    canais = _ok(requests.get(f"{BASE}/integrations", headers=_cabecalho(), timeout=30))
    tk = [c for c in canais if c.get("identifier") == "tiktok" and not c.get("disabled")]
    if not tk:
        raise RuntimeError("Nenhuma conta TikTok conectada no Postiz.")
    return tk[0]


def enviar_video(caminho):
    with open(caminho, "rb") as f:
        return _ok(requests.post(f"{BASE}/upload", headers=_cabecalho(),
                                 files={"file": (os.path.basename(caminho), f, "video/mp4")}, timeout=600))


def agendar(canal_id, midia, texto, titulo, quando_utc, cfg):
    corpo = {
        "type": "schedule", "date": quando_utc, "shortLink": False, "tags": [],
        "posts": [{
            "integration": {"id": canal_id},
            "value": [{"content": texto, "image": [{"id": midia["id"], "path": midia["path"]}]}],
            "settings": {
                "__type": "tiktok", "title": titulo[:90],
                "privacy_level": cfg["privacidade"],
                "duet": cfg["permitir_duet"], "stitch": cfg["permitir_stitch"],
                "comment": cfg["permitir_comentarios"], "autoAddMusic": "no",
                "brand_content_toggle": False, "brand_organic_toggle": False,
                "video_made_with_ai": cfg["rotulo_ia"],
                "content_posting_method": "DIRECT_POST",
            },
        }],
    }
    return _ok(requests.post(f"{BASE}/posts", headers=_cabecalho(), json=corpo, timeout=60))
