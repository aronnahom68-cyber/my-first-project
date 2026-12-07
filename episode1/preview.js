const { chromium } = require('playwright');
(async () => {
  const times = process.argv.slice(2).map(Number);
  const out = '/tmp/claude-0/s/746321304910/scratchpad/prev/';
  require('fs').mkdirSync(out,{recursive:true});
  const b = await chromium.launch();
  const p = await b.newPage({viewport:{width:1920,height:1080}});
  p.on('pageerror',e=>console.log('PAGEERR',e.message));
  p.on('console',m=>{if(m.type()==='error')console.log('CONSOLE',m.text())});
  await p.goto('file://'+__dirname+'/scene.html');
  for (const t of times) {
    const t0=Date.now();
    await p.evaluate(t=>window.draw(t), t);
    await p.screenshot({path:out+'t'+t.toFixed(2)+'.jpg',type:'jpeg',quality:88});
    console.log('t',t,Date.now()-t0,'ms');
  }
  await b.close();
})();
