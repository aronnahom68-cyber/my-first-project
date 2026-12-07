const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.log('PAGEERR', e.message)); p.on('console', m => console.log(m.text()));
  await p.goto('file://' + __dirname + '/' + process.argv[2]);
  await p.screenshot({ path: process.argv[3] }); await b.close();
})();
