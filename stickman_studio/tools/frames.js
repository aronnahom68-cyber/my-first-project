// usage: node tools/frames.js out_dir t1 t2 t3 ...   (renders PNG/JPG stills of given times)
const { chromium } = require('playwright');
(async () => {
  const [out, ...ts] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.log('PAGEERR', e.message)); p.on('console', m => console.log('LOG', m.text()));
  await p.goto('file://' + require('path').resolve(__dirname, '../scene.html') + '?nolive');
  console.log((await p.evaluate(() => LOG.join('\n'))));
  require('fs').mkdirSync(out, { recursive: true });
  for (const t of ts) { await p.evaluate(t => draw(t), +t); await p.screenshot({ path: `${out}/f_${(+t).toFixed(2)}.jpg`, type: 'jpeg', quality: 88 }); }
  await b.close();
})();
