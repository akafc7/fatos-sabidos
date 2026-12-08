# TikTok — motivação e mentalidade

Pipeline que transforma roteiros em vídeos verticais prontos e os agenda no TikTok.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tk.py produzir 2026-12-08
.venv/bin/python tk.py agendar 2026-12-08 --teste
```

Requer `ffmpeg`, Node.js e Playwright com Chromium. O agendamento usa a API do Postiz (`POSTIZ_API_KEY`).
Regras de conteúdo e rotina diária: veja `CLAUDE.md`.
