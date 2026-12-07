// pose sheet: renders one pose from 6 camera angles to check the rig reads as a real 3D body
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.log('PAGEERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text()); });
  await p.goto('file://' + __dirname + '/posetest.html');
  await p.screenshot({ path: process.argv[2] || '/tmp/claude-0/s/746321304910/scratchpad/posetest.png' });
  await b.close();
})();
