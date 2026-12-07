globalThis.SM={}; for (const f of ['core','camera','chardraw','moves','env','analyze','fx']) { try { require('../engine/'+f+'.js'); } catch(e){ } }
require('../story/ep1.js'); const S=SM.buildStory();
const t=+process.argv[2], a=process.argv[3], aj=process.argv[4], b=process.argv[5], bj=process.argv[6];
const ja=SM.evalChar(a,t,{noScarf:true}), jb=SM.evalChar(b,t,{noScarf:true});
const V=SM.V; console.log('att',aj,ja[aj].map(x=>x.toFixed(2)),'def',bj,jb[bj].map(x=>x.toFixed(2)),'gap',V.len(V.sub(ja[aj],jb[bj])).toFixed(2));
console.log('pelA',ja.pel.map(x=>x.toFixed(2)),'pelB',jb.pel.map(x=>x.toFixed(2)), 'R', ja.R.map(x=>x.toFixed(2)), jb.R.map(x=>x.toFixed(2)));
