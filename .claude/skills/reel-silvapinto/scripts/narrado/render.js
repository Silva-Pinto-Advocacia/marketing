// Render de um molde narrado (moldes/<id>/index.html) com Playwright.
//   node render.js --molde <id> --roteiro roteiro.json --palavras words.json --w 1080 --h 1920 \
//        --modo eventos|previa|video [--tempos "0.5,3,9"] [--saida arquivo_ou_pasta] [--paginas 3] [--fim 42.1]
// eventos: imprime JSON {dur, EVENTS} (tempos de impacto, troca de cena e tiques, para o som)
// previa : PNGs nos tempos pedidos, na pasta --saida
// video  : MP4 sem áudio em --saida; os quadros são divididos em --paginas blocos contínuos, cada um
//          renderizado num Chromium próprio e codificado num ffmpeg próprio, e os blocos são emendados sem
//          recodificar (concat -c copy). A página é determinística (cada quadro só depende de t).
//          H.264 High yuv420p, CRF 17 com teto de 10 Mb/s: já é a qualidade final (a mixagem só copia o vídeo).
const fs = require('fs'); const path = require('path'); const http = require('http'); const { spawn, spawnSync } = require('child_process');
const pwCandidates = ['playwright', path.join(process.cwd(), 'node_modules', 'playwright'), '/opt/node22/lib/node_modules/playwright', '/opt/node-tools/node_modules/playwright', '/usr/lib/node_modules/playwright'];
let chromium = null; for (const c of pwCandidates) { try { chromium = require(c).chromium; break; } catch (e) {} }
if (!chromium) { console.error('playwright não encontrado: npm i playwright@1.56.1 na pasta de trabalho'); process.exit(1); }

const a = {}; const av = process.argv.slice(2); for (let i = 0; i < av.length; i += 2) a[av[i].replace(/^--/, '')] = av[i + 1];
const SKILL = path.resolve(__dirname, '..', '..');
const roteiroPath = path.resolve(a.roteiro); const ROT_DIR = path.dirname(roteiroPath);
const ROTEIRO = JSON.parse(fs.readFileSync(roteiroPath, 'utf8'));
const WORDS = JSON.parse(fs.readFileSync(path.resolve(a.palavras), 'utf8'));
// temas de cor por órgão, comuns a todos os moldes (moldes/temas.json); o molde escolhe pelo roteiro (orgao / tema)
const temasPath = path.join(SKILL, 'moldes', 'temas.json');
const TEMAS = fs.existsSync(temasPath) ? JSON.parse(fs.readFileSync(temasPath, 'utf8')) : null;
const W = +(a.w || 1080), H = +(a.h || 1920), FPS = +(a.fps || 30), modo = a.modo || 'previa';
const MT = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.json': 'application/json' };

// raiz = pasta da skill (/assets, /moldes); /roteiro/ = pasta do roteiro (brasão do órgão)
const srv = http.createServer((q, r) => {
  let u = decodeURIComponent(q.url.split('?')[0]); let base = SKILL;
  if (u.startsWith('/roteiro/')) { base = ROT_DIR; u = u.slice('/roteiro'.length); }
  const f = path.join(base, u); if (!f.startsWith(base)) { r.writeHead(403); r.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MT[path.extname(f).toLowerCase()] || 'application/octet-stream' }); r.end(d); });
});

async function abrir(browser, port) {
  const pg = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  pg.on('pageerror', e => console.error('[erro na página]', e.message));
  await pg.addInitScript(({ R, Wd, Tm }) => { window.ROTEIRO = R; window.WORDS = Wd; window.TEMAS = Tm; }, { R: ROTEIRO, Wd: WORDS, Tm: TEMAS });
  await pg.goto(`http://127.0.0.1:${port}/moldes/${a.molde}/index.html?w=${W}&h=${H}${a.fim ? '&end=' + a.fim : ''}`);
  const ok = await pg.evaluate(() => window.READY);
  if (!ok) { const e = await pg.evaluate(() => window.ERRO); throw new Error('roteiro recusado pelo molde: ' + e); }
  return pg;
}

(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const port = srv.address().port;
  const browser = await chromium.launch();
  try {
    const pg = await abrir(browser, port);
    const dur = await pg.evaluate(() => window.DUR);
    if (modo === 'eventos') {
      const ev = await pg.evaluate(() => window.EVENTS); console.log(JSON.stringify(ev));
    } else if (modo === 'previa') {
      fs.mkdirSync(a.saida, { recursive: true });
      for (const t of a.tempos.split(',').map(Number)) { await pg.evaluate(t => setTime(t), t); await pg.screenshot({ path: path.join(a.saida, `t${t.toFixed(2).padStart(6, '0')}.png`) }); }
      console.error(`prévia: ${a.tempos.split(',').length} quadros em ${a.saida}`);
    } else {
      const N = Math.round(dur * FPS), K = Math.max(1, Math.min(+(a.paginas || 3), 8));
      // um navegador por bloco: abas no mesmo navegador dividem o processo de composição e quase não ganham
      const extras = []; for (let i = 1; i < K; i++) extras.push(await chromium.launch());
      const pages = [pg]; for (const bx of extras) pages.push(await abrir(bx, port));
      // PNG pelo CDP com optimizeForSpeed: o mesmo PNG sem perda, ~2,7x mais rápido que page.screenshot
      const cdps = await Promise.all(pages.map(p => p.context().newCDPSession(p)));
      const tmp = a.saida + '.partes'; fs.mkdirSync(tmp, { recursive: true });
      const t0 = Date.now(); let feitos = 0;
      const bloco = async (pi) => {
        const ini = Math.floor(N * pi / K), fim = Math.floor(N * (pi + 1) / K), out = path.join(tmp, `p${pi}.mp4`);
        const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
          '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', String(a.crf || 17),
          '-maxrate', '10M', '-bufsize', '18M', '-g', String(FPS * 2), '-r', String(FPS), out], { stdio: ['pipe', 'inherit', 'inherit'] });
        const fechou = new Promise(r => ff.on('close', r));
        for (let i = ini; i < fim; i++) {
          await pages[pi].evaluate(t => setTime(t), i / FPS);
          const buf = Buffer.from((await cdps[pi].send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true })).data, 'base64');
          if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
          if (++feitos % 150 === 0) console.error(`quadro ${feitos}/${N} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
        }
        ff.stdin.end(); const code = await fechou; if (code) throw new Error('ffmpeg falhou no bloco ' + pi);
        return out;
      };
      const partes = await Promise.all(pages.map((_, i) => bloco(i)));
      const lista = path.join(tmp, 'lista.txt'); fs.writeFileSync(lista, partes.map(p => `file '${path.resolve(p)}'`).join('\n'));
      const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', a.saida], { stdio: 'inherit' });
      if (r.status) throw new Error('concat falhou');
      fs.rmSync(tmp, { recursive: true, force: true }); for (const bx of extras) await bx.close();
      console.error(`vídeo: ${N} quadros, ${K} Chromium em paralelo, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
    }
  } catch (e) { console.error(String(e.message || e)); process.exitCode = 2; }
  await browser.close(); srv.close();
})();
