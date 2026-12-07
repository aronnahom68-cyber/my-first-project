/* STICKMAN STUDIO - derives sound/FX events from the animation itself (footsteps, landings, whooshes) so audio always syncs */
var SM = globalThis.SM = globalThis.SM || {};
(function () {
'use strict';
const V = SM.V;
SM.analyze = function () {
  const S = SM.story, dt = 1 / 60, steps = [], whooshes = [], lands = [];
  for (const who of ['red', 'blue']) {
    const last = { anL: -9, anR: -9 }; let prevY = { anL: 1, anR: 1 }, prevP = null, prevPel = null, lastW = { hdL: -9, hdR: -9, anL: -9, anR: -9 };
    const hist = [];
    for (let t = 0.05; t < S.duration; t += dt) {
      const J = SM.evalChar(who, t, { noScarf: true });
      for (const k of ['anL', 'anR']) {
        const y = J[k][1];
        if (y < 0.14 && prevY[k] >= 0.14 && t - last[k] > 0.14 && (J.speed > 0.5 || (prevP && V.len(V.sub(J[k], prevP[k])) > 0.018 * 1))) {
          steps.push({ t, who, pos: [J[k][0], 0, J[k][2]], p: Math.min(1, 0.25 + J.speed * 0.12) }); last[k] = t;
        }
        prevY[k] = y;
      }
      if (prevPel && J.pel[1] - prevPel[1] < -0.025 && prevPel[1] > 0.0 && J.p.air < 0.3 && (hist.length > 6)) {
        const drop = hist[hist.length - 6] - J.pel[1];
        if (drop > 0.5 && J.pel[1] - prevPel[1] > -0.2 && !lands.some(l => l.who === who && Math.abs(l.t - t) < 0.4)) { /* placeholder: handled below */ }
      }
      hist.push(J.pel[1]); if (hist.length > 30) hist.shift();
      // whooshes from limb speed peaks
      if (prevP) for (const k of ['hdL', 'hdR', 'anL', 'anR']) {
        const sp = V.len(V.sub(J[k], prevP[k])) / dt;
        if (sp > (k[0] === 'h' ? 9 : 10) && t - lastW[k] > 0.3) { whooshes.push({ t, who, speed: sp }); lastW[k] = t; }
      }
      prevP = J; prevPel = J.pel;
    }
    // landings: pelvis height falling fast onto the ground (air channel descending)
    for (let t = 0.1; t < S.duration; t += dt) {
      const a0 = SM.evalChar(who, t - 0.08, { noScarf: true, noAttach: true }), a1 = SM.evalChar(who, t, { noScarf: true, noAttach: true });
      const vy = (a1.pel[1] - a0.pel[1]) / 0.08, onGround = Math.min(a1.anL[1], a1.anR[1], a1.hdL[1], a1.hdR[1], a1.headC[1] - 0.19) < 0.08;
      if (vy < -2.2 && onGround && !lands.some(l => l.who === who && Math.abs(l.t - t) < 0.5)) lands.push({ t, who, pos: [a1.pel[0], 0, a1.pel[2]], p: Math.min(3, -vy * 0.45) });
    }
  }
  S.steps = steps.sort((a, b) => a.t - b.t); S.whooshes = whooshes.sort((a, b) => a.t - b.t); S.lands = lands.sort((a, b) => a.t - b.t);
};
})();
