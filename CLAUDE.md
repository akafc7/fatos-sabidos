# Desconforto Diário — canal TikTok de choque de realidade (pt-BR)

Vídeos verticais sem rosto, em preto e branco: narração IA + animação minimalista de bonecos (estilo definido pelos vídeos de referência do dono do canal).
Meta: 3 vídeos por dia, agendados via Postiz.

## Rotina diária (tarefa agendada)
1. Preparar: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` (se `.venv` não existir).
2. Ler `ideias/banco.md` e os últimos 7 arquivos de `roteiros/` para não repetir tema nem gancho.
3. Criar `roteiros/AAAA-MM-DD.json` (dia seguinte, fuso America/Sao_Paulo) com 3 roteiros no formato dos arquivos existentes.
4. `.venv/bin/python tk.py produzir AAAA-MM-DD`
5. `.venv/bin/python tk.py agendar AAAA-MM-DD`
6. Entrega (pedido do dono): enviar os `.mp4` do dia e um `legendas.txt` (título, horário sugerido, legenda e hashtags de cada vídeo) para o Google Drive dele, numa subpasta `AAAA-MM-DD` dentro da pasta "Desconforto Diário" (id `1TmaX3fuZhSYhOuYF9JeSDGXblxBiof55`), pelo conector do Google Drive. É assim que os vídeos chegam ao PC dele.
7. Marcar as ideias usadas em `ideias/banco.md`, acrescentar 3 ideias novas, fazer commit e push.
Se a narração ou o agendamento falhar, não inventar resultado: relatar o erro.

## Regras de roteiro
- Ritmo (pedido do dono): fala rápida e contínua, sem pausas — o `tk.py` corta o silêncio entre frases (corte seco). Não desacelerar a voz nem inserir respiros.
- 90 a 120 palavras (30 a 40 s com abertura e encerramento), divididas em 16 a 24 cenas. Cada cena = uma frase curta (`fala`) de 1 a 2,5 s.
- Tom (pedido do dono): agressivo, choque de realidade, linguagem popular de rua ("tá", "pra", "parada", "vacilo"). Palavrão liberado (porra, caralho, merda, foda-se), 2 a 4 por vídeo, onde dá peso — não em toda frase. A bronca é contra a desculpa e a preguiça, nunca contra grupos de pessoas, e nada de incentivar violência ou autoagressão.
- Voz escolhida pelo dono: Antonio (pt-BR nativa), +16%, sem alterar tom nem saturar — ele rejeitou as multilíngues por sotaque de gringo e a versão tratada por soar robótica. Não mudar sem pedido.
- Usar exclamação nas ordens: é o que deixa a voz mais dura.
- Slogan: "Desconforto Diário. Coisas que você não quer ouvir, mas precisa escutar." A abertura (nome + slogan na tela), o encerramento (nome + slogan narrados) e o selo são inseridos automaticamente pelo `tk.py` a partir de `canal` e `slogan` no `config.json`; não escrever nos roteiros.
- Cena 1 é o gancho: uma ordem ou provocação de 1 a 5 palavras, com `banner` em `zoom` (até 16 letras com `fs` 66; mais curto pode ir até `fs` 100).
- Meio: dor que a pessoa reconhece -> virada ("Mas presta atenção") -> regra ou passos concretos.
- Final: duas cenas `limpo` com texto `grande`; a última é uma palavra só (AGORA, HOJE, VOLTA). A chamada (salvar, comentar, enviar) vai na legenda do post, não na narração.
- Escrever números por extenso na `fala` (o TTS lê melhor); nos textos da tela pode usar algarismos.
- Proibido: citações atribuídas a pessoas reais, promessas de dinheiro ou saúde, dados inventados, textos ou marcas de outros criadores.
- Legenda do post: 1 ou 2 linhas + chamada. 5 a 6 hashtags sem acento.

## Regras visuais (não mudar)
- Só preto, branco e cinza. Nenhuma cor.
- Protagonista = boneco branco cheio (`heroi`). Apagado e sentado (`brilho` 0.3 a 0.6) enquanto está na dor; em pé com `brilho` 1 depois da virada. Os outros são bonecos em contorno (`pessoas`).
- `topo`: frase-resumo da cena em maiúsculas, até 28 letras.
- Área útil: x de 120 a 960; objetos flutuantes com y de 780 a 1050; o chão fica em y=1175. Herói normalmente em x=200 a 300, objetos à direita (x=600 a 800). Não sobrepor objeto e herói.
- Alternar `"cidade": true` (fundo com prédios e pontos) entre os vídeos do dia. `selo` = tema em 1 ou 2 palavras.
- Depois de produzir, extrair um quadro de cada cena e conferir sobreposições antes de agendar.

## Formato de cena
`{"fala", "topo", "heroi": {"x", "pose": "pe"|"sentado", "brilho", "pulo"} ou ausente, "limpo": true (sem chão), "itens": [...]}`
Os itens entram em sequência; `"apos": 0..1` fixa a entrada como fração da cena; `"fica": true` evita o fade de saída.
Itens (`tipo`): `banner` (t,x,y,fs,zoom) · `balao` (t,x,y,tracejado) · `pessoas` (n,x,gap,baloes[],coroa,op) · `lista` (x,y,w,linhas[{t,sub,ok}]) · `calendario` (t,x,y,fs) · `relogio` (x,y,vel) · `despertador` · `celular` (x,y) · `porta` (x,abre) · `grafico` (x,y,pts) · `bateria` (x,y) · `trofeu` (x) · `moedas` (x,n) · `muro` (x,cols,lin) · `lua` (x,y) · `zzz` · `seta` (x,y,c) · `xis` (x,y) · `texto` (t,x,y,fs) · `contagem` (x,y,ns: números grandes em sequência) · `grande` (t,fs,zoom).
Novos objetos: acrescentar uma função em `ITENS` no arquivo `tiktok/animacao/palco.html`.

## Peças
- `tk.py` — `produzir DATA [ID]` e `agendar DATA` (`--teste` não envia nada).
- `tiktok/animacao/palco.html` + `filmar.js` — motor da animação (Chromium via Playwright -> ffmpeg).
- `config.json` — voz, horários, opções do TikTok.
- `assets/logo/logo-perfil.png` — foto de perfil escolhida pelo dono (boneco + balão com exclamação); fonte em `assets/logo/logo2.html` (opção G).
- `assets/musicas/*.mp3` — batidas trap/hip-hop sem copyright (Mixkit; ver `CREDITOS.md`). Cada roteiro escolhe uma com `"musica": "nome-do-arquivo"`; variar entre os vídeos do dia e não repetir a do dia anterior. O volume baixa sozinho sob a voz.
