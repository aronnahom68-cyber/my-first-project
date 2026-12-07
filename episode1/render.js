const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const out = '/tmp/claude-0/s/746321304910/scratchpad/frames/';
  fs.mkdirSync(out,{recursive:true});
  const TL = require('./timeline.js'); const total = TL.duration*TL.fps;
  const b = await chromium.launch();
  const p = await b.newPage({viewport:{width:1920,height:1080}});
  p.on('pageerror',e=>{console.log('PAGEERR',e.message);process.exit(1)});
  await p.goto('file://'+__dirname+'/scene.html');
  const t0=Date.now();
  for (let i=parseInt(process.argv[2]||'0');i<total;i++) {
    await p.evaluate(t=>window.draw(t), i/TL.fps);
    await p.screenshot({path:out+'f'+String(i).padStart(4,'0')+'.jpg',type:'jpeg',quality:93});
    if (i%100===0) console.log('frame',i,'/',total,((Date.now()-t0)/1000).toFixed(0)+'s');
  }
  await b.close(); console.log('done',((Date.now()-t0)/1000).toFixed(0)+'s');
})();
