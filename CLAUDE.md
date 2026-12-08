# Canal TikTok — motivação e mentalidade (pt-BR)

Vídeos verticais sem rosto: narração IA + legendas palavra a palavra + fundo animado.
Meta: 3 vídeos por dia, agendados via Postiz.

## Rotina diária (tarefa agendada)
1. Preparar: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` (se `.venv` não existir).
2. Ler `ideias/banco.md` e os últimos 7 arquivos de `roteiros/` para não repetir tema nem gancho.
3. Criar `roteiros/AAAA-MM-DD.json` (dia seguinte, fuso America/Sao_Paulo) com 3 roteiros no formato dos arquivos existentes.
4. `.venv/bin/python tk.py produzir AAAA-MM-DD`
5. `.venv/bin/python tk.py agendar AAAA-MM-DD`
6. Marcar as ideias usadas em `ideias/banco.md`, acrescentar 3 ideias novas, fazer commit e push.
Se a narração ou o agendamento falhar, não inventar resultado: relatar o erro.

## Regras de roteiro
- 55 a 75 palavras (20 a 30 s). Frases curtas, linguagem falada, "você".
- Primeira frase é o gancho: afirmação contraintuitiva, promessa concreta ou "ninguém te conta isso". Sem "olá" nem introdução.
- Uma ideia por vídeo, com algo acionável (regra, passo, pergunta).
- Última frase é uma chamada: salvar, comentar uma palavra ou enviar para alguém.
- Variar os formatos do dia: 1 regra/método, 1 reflexão, 1 lista de passos.
- Escrever números por extenso na narração (o TTS lê melhor).
- Proibido: citações atribuídas a pessoas reais, promessas de dinheiro ou saúde, dados inventados, textos copiados de outros criadores.
- Legenda do post: 1 ou 2 linhas + chamada. 5 a 6 hashtags sem acento, misturando amplas e de nicho.

## Peças
- `tk.py` — comandos `produzir` e `agendar` (`--teste` não envia nada).
- `config.json` — voz, horários, cores, opções do TikTok.
- `assets/clipes/*.mp4` — opcional: clipes verticais próprios usados como fundo no lugar do gradiente.
