// exports sound events derived from the animation -> events.json (used by audio.py)
globalThis.SM = {}; for (const f of ['core', 'camera', 'chardraw', 'moves', 'env', 'analyze', 'fx']) { try { require('../engine/' + f + '.js'); } catch (e) { } }
require('../story/ep1.js'); const S = SM.buildStory(); SM.analyze();
const r = a => Math.round(a * 1000) / 1000;
const impacts = S.impacts.map(e => { const J = SM.evalChar(e.who, e.t, { noScarf: true }); return { t: e.t, p: e.p, expl: !!e.expl, ground: !!e.ground, x: r(J[e.j][0]) }; });
const out = { duration: S.duration, impacts, steps: S.steps.map(s => ({ t: r(s.t), p: r(s.p), who: s.who, x: r(s.pos[0]) })), whooshes: S.whooshes.map(s => ({ t: r(s.t), v: r(s.speed) })),
  lands: S.lands.map(s => ({ t: r(s.t), p: r(s.p) })), lightning: S.env.lightning, tank: S.env.tank.breakT, shatter: S.env.blackout.t0, rain: S.env.rain, beacon: S.env.beacon,
  speed: S.speedLines.map(s => s.t) };
require('fs').writeFileSync(require('path').resolve(__dirname, '../events.json'), JSON.stringify(out));
console.log('events', impacts.length, 'impacts', out.steps.length, 'steps', out.whooshes.length, 'whooshes', out.lands.length, 'lands');
