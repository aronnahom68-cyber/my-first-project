// usage: node tools/render.js outDir fps [workers]   -> renders every frame as JPG using N parallel Chromium pages
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const [out, fpsS, wS] = process.argv.slice(2); const fps = +fpsS || 30, workers = +wS || 4; fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const url = 'file://' + path.resolve(__dirname, '../scene.html') + '?nolive';
  const probe = await b.newPage({ viewport: { width: 1920, height: 1080 } }); await probe.goto(url); const dur = await probe.evaluate(() => DURATION); await probe.close();
  const N = Math.round(dur * fps), per = Math.ceil(N / workers);
  await Promise.all(Array.from({ length: workers }, async (_, w) => {
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', e => console.log('PAGEERR', e.message)); await p.goto(url);
    const a = w * per, z = Math.min(N, a + per);
    for (let i = a; i < z; i++) { await p.evaluate(t => draw(t), i / fps); await p.screenshot({ path: `${out}/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 }); if (i % 60 === 0) console.log('w' + w, i, '/', z); }
  }));
  await b.close(); console.log('done', N);
})();
