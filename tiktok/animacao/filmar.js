// Renderiza o palco quadro a quadro com o Chromium e envia para o ffmpeg.
// Uso: node filmar.js dados.json saida.mp4 [fps]   |   node filmar.js dados.json quadro.png --quadro 3.2
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

(async () => {
  const [dadosArq, saida, a3, a4] = process.argv.slice(2);
  const dados = JSON.parse(fs.readFileSync(dadosArq, 'utf8'));
  const url = 'file://' + path.join(__dirname, 'palco.html');
  const browser = await chromium.launch();
  const N = a3 === '--quadro' ? 1 : 4;
  const paginas = [];
  for (let i = 0; i < N; i++) {
    const p = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.goto(url);
    await p.evaluate(d => window.iniciar(d), dados);
    paginas.push(p);
  }
  if (a3 === '--quadro') {
    await paginas[0].evaluate(t => window.desenhar(t), parseFloat(a4));
    await paginas[0].screenshot({ path: saida });
    await browser.close();
    return;
  }
  const fps = parseInt(a3 || '30', 10);
  const total = Math.ceil(dados.dur * fps);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', saida], { stdio: ['pipe', 'inherit', 'inherit'] });
  const fim = new Promise((ok, erro) => ff.on('close', c => (c === 0 ? ok() : erro(new Error('ffmpeg saiu com ' + c)))));
  for (let f = 0; f < total; f += N) {
    const lote = await Promise.all(paginas.map(async (p, i) => {
      if (f + i >= total) return null;
      await p.evaluate(t => window.desenhar(t), (f + i) / fps);
      return p.screenshot({ type: 'jpeg', quality: 93 });
    }));
    for (const b of lote) if (b && !ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await fim;
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
